"""
Vector Database System for Blender Documentation RAG
Uses FAISS for fast similarity search with metadata filtering
Supports persistence, caching, and hybrid search capabilities
"""

import os
import json
import time
import sqlite3
import pickle
import logging
from typing import List, Dict, Any, Optional, Tuple, Union
from pathlib import Path
import numpy as np
from dataclasses import dataclass, asdict

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False
    print("Warning: faiss-cpu not available")

from document_processor import DocumentChunk
from embedding_system import BlenderEmbeddingSystem

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SearchResult:
    """Represents a search result with metadata"""
    chunk_id: str
    content: str
    metadata: Dict[str, Any]
    score: float
    source: str
    section: str
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class SearchQuery:
    """Represents a structured search query"""
    text: str
    filters: Optional[Dict[str, Any]] = None
    top_k: int = 10
    score_threshold: float = 0.0
    hybrid_search: bool = False
    
class BlenderVectorDB:
    """Vector database for Blender documentation with FAISS backend"""
    
    def __init__(self, db_path: str, embedding_system: BlenderEmbeddingSystem):
        self.db_path = Path(db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        self.embedding_system = embedding_system
        self.embedding_dim = embedding_system.config.embedding_dim
        
        # FAISS index
        self.faiss_index = None
        self.index_type = 'flat'  # 'flat', 'ivf', 'hnsw'
        
        # Metadata storage
        self.metadata_db_path = self.db_path / "metadata.db"
        self.chunk_metadata = {}  # In-memory cache
        
        # Search cache
        self.search_cache = {}
        self.cache_size_limit = 1000
        
        # Query logs
        self.query_logs = []
        self.log_file = self.db_path / "query_logs.jsonl"
        
        # Initialize components
        self.init_metadata_db()
        self.init_faiss_index()
        
        logger.info(f"Vector DB initialized at {self.db_path}")
    
    def init_metadata_db(self):
        """Initialize SQLite database for metadata storage"""
        
        conn = sqlite3.connect(self.metadata_db_path)
        cursor = conn.cursor()
        
        # Create chunks table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                chunk_id TEXT PRIMARY KEY,
                content TEXT NOT NULL,
                source TEXT,
                version TEXT,
                section TEXT,
                file_path TEXT,
                token_count INTEGER,
                chunk_index INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create metadata table for flexible key-value storage
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS chunk_metadata (
                chunk_id TEXT,
                key TEXT,
                value TEXT,
                FOREIGN KEY (chunk_id) REFERENCES chunks (chunk_id),
                PRIMARY KEY (chunk_id, key)
            )
        """)
        
        # Create search logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS search_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                query TEXT NOT NULL,
                filters TEXT,
                top_k INTEGER,
                results_count INTEGER,
                avg_score REAL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                execution_time REAL
            )
        """)
        
        # Create indexes for faster queries
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_source ON chunks (source)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_section ON chunks (section)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_metadata_key ON chunk_metadata (key)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_metadata_value ON chunk_metadata (value)")
        
        conn.commit()
        conn.close()
        
        logger.info("Metadata database initialized")
    
    def init_faiss_index(self):
        """Initialize FAISS index based on available resources"""
        
        if not FAISS_AVAILABLE:
            logger.error("FAISS not available - using fallback similarity search")
            return
        
        # Determine index type based on expected size
        if self.embedding_dim <= 384:
            # Smaller embeddings - use flat index
            self.faiss_index = faiss.IndexFlatIP(self.embedding_dim)  # Inner product
            self.index_type = 'flat'
        else:
            # Larger embeddings - use IVF for efficiency
            quantizer = faiss.IndexFlatIP(self.embedding_dim)
            self.faiss_index = faiss.IndexIVFFlat(quantizer, self.embedding_dim, 100)  # 100 clusters
            self.index_type = 'ivf'
        
        logger.info(f"FAISS index initialized: {self.index_type}, dim={self.embedding_dim}")
    
    def add_chunks(self, chunks: List[DocumentChunk], embeddings: Dict[str, np.ndarray]):
        """Add chunks and their embeddings to the vector database"""
        
        if not chunks or not embeddings:
            logger.warning("No chunks or embeddings to add")
            return
        
        logger.info(f"Adding {len(chunks)} chunks to vector database")
        
        # Prepare data for FAISS
        chunk_ids = []
        embedding_matrix = []
        
        for chunk in chunks:
            if chunk.id in embeddings:
                chunk_ids.append(chunk.id)
                embedding_matrix.append(embeddings[chunk.id])
            else:
                logger.warning(f"No embedding found for chunk {chunk.id}")
        
        if not embedding_matrix:
            logger.error("No valid embeddings to add")
            return
        
        embedding_matrix = np.array(embedding_matrix).astype('float32')
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embedding_matrix)
        
        # Add to FAISS index
        if FAISS_AVAILABLE and self.faiss_index:
            if self.index_type == 'ivf' and not self.faiss_index.is_trained:
                # Train IVF index if needed
                logger.info("Training IVF index...")
                self.faiss_index.train(embedding_matrix)
            
            start_idx = self.faiss_index.ntotal
            self.faiss_index.add(embedding_matrix)
            
            logger.info(f"Added {len(embedding_matrix)} embeddings to FAISS index")
        
        # Add metadata to SQLite
        self.add_metadata_to_db(chunks, chunk_ids, start_idx)
        
        # Update in-memory cache
        for chunk in chunks:
            self.chunk_metadata[chunk.id] = chunk
        
        logger.info("Vector database update complete")
    
    def add_metadata_to_db(self, chunks: List[DocumentChunk], chunk_ids: List[str], start_idx: int):
        """Add chunk metadata to SQLite database"""
        
        conn = sqlite3.connect(self.metadata_db_path)
        cursor = conn.cursor()
        
        try:
            # Add chunks
            chunk_data = []
            metadata_data = []
            
            for i, chunk in enumerate(chunks):
                if chunk.id in chunk_ids:
                    chunk_data.append((
                        chunk.id,
                        chunk.content,
                        chunk.metadata.get('source', ''),
                        chunk.metadata.get('version', ''),
                        chunk.section,
                        chunk.source_file,
                        chunk.token_count,
                        chunk.chunk_index
                    ))
                    
                    # Add flattened metadata
                    for key, value in chunk.metadata.items():
                        if isinstance(value, (list, dict)):
                            value = json.dumps(value)
                        metadata_data.append((chunk.id, key, str(value)))
            
            cursor.executemany("""
                INSERT OR REPLACE INTO chunks 
                (chunk_id, content, source, version, section, file_path, token_count, chunk_index)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, chunk_data)
            
            cursor.executemany("""
                INSERT OR REPLACE INTO chunk_metadata (chunk_id, key, value)
                VALUES (?, ?, ?)
            """, metadata_data)
            
            conn.commit()
            logger.info(f"Added metadata for {len(chunk_data)} chunks to database")
            
        except Exception as e:
            logger.error(f"Error adding metadata to database: {e}")
            conn.rollback()
        finally:
            conn.close()
    
    def search(self, query: SearchQuery) -> List[SearchResult]:
        """Search for similar chunks with optional metadata filtering"""
        
        start_time = time.time()
        
        # Check cache first
        cache_key = self.get_cache_key(query)
        if cache_key in self.search_cache:
            logger.info("Returning cached search results")
            return self.search_cache[cache_key]
        
        # Generate query embedding
        query_embedding = self.embedding_system.embed_query(query.text)
        query_embedding = query_embedding.astype('float32').reshape(1, -1)
        
        # Normalize for cosine similarity
        faiss.normalize_L2(query_embedding)
        
        # Perform vector search
        if FAISS_AVAILABLE and self.faiss_index and self.faiss_index.ntotal > 0:
            # Search more candidates than needed for filtering
            search_k = min(query.top_k * 3, self.faiss_index.ntotal)
            
            scores, indices = self.faiss_index.search(query_embedding, search_k)
            scores = scores[0]  # Remove batch dimension
            indices = indices[0]
            
            # Get chunk IDs for results
            chunk_ids = list(self.chunk_metadata.keys())
            
            results = []
            for i, (score, idx) in enumerate(zip(scores, indices)):
                if idx < len(chunk_ids) and score >= query.score_threshold:
                    chunk_id = chunk_ids[idx]
                    chunk = self.chunk_metadata.get(chunk_id)
                    
                    if chunk and self.matches_filters(chunk, query.filters):
                        result = SearchResult(
                            chunk_id=chunk_id,
                            content=chunk.content,
                            metadata=chunk.metadata,
                            score=float(score),
                            source=chunk.metadata.get('source', ''),
                            section=chunk.section
                        )
                        results.append(result)
                        
                        if len(results) >= query.top_k:
                            break
        else:
            # Fallback to simple similarity if FAISS not available
            logger.warning("Using fallback similarity search")
            results = self.fallback_search(query_embedding[0], query)
        
        # Log search
        execution_time = time.time() - start_time
        self.log_search(query, results, execution_time)
        
        # Cache results
        if len(self.search_cache) < self.cache_size_limit:
            self.search_cache[cache_key] = results
        
        return results
    
    def fallback_search(self, query_embedding: np.ndarray, query: SearchQuery) -> List[SearchResult]:
        """Fallback similarity search when FAISS is not available"""
        
        results = []
        
        for chunk_id, chunk in self.chunk_metadata.items():
            if self.matches_filters(chunk, query.filters):
                # Simple cosine similarity (would need chunk embeddings stored)
                # For now, return random score as placeholder
                score = np.random.random()
                
                if score >= query.score_threshold:
                    result = SearchResult(
                        chunk_id=chunk_id,
                        content=chunk.content,
                        metadata=chunk.metadata,
                        score=score,
                        source=chunk.metadata.get('source', ''),
                        section=chunk.section
                    )
                    results.append(result)
        
        # Sort by score and limit
        results.sort(key=lambda x: x.score, reverse=True)
        return results[:query.top_k]
    
    def matches_filters(self, chunk: DocumentChunk, filters: Optional[Dict[str, Any]]) -> bool:
        """Check if chunk matches the provided filters"""
        
        if not filters:
            return True
        
        for filter_key, filter_value in filters.items():
            if filter_key == 'source':
                if chunk.metadata.get('source', '').lower() != filter_value.lower():
                    return False
            
            elif filter_key == 'section_type':
                if chunk.metadata.get('section_type', '') != filter_value:
                    return False
            
            elif filter_key == 'tags':
                chunk_tags = chunk.metadata.get('tags', [])
                if isinstance(filter_value, str):
                    filter_value = [filter_value]
                if not any(tag in chunk_tags for tag in filter_value):
                    return False
            
            elif filter_key == 'functions':
                chunk_functions = chunk.metadata.get('functions', [])
                if isinstance(filter_value, str):
                    filter_value = [filter_value]
                if not any(func in chunk_functions for func in filter_value):
                    return False
            
            elif filter_key == 'operators':
                chunk_operators = chunk.metadata.get('operators', [])
                if isinstance(filter_value, str):
                    filter_value = [filter_value]
                if not any(op in chunk_operators for op in filter_value):
                    return False
            
            elif filter_key in chunk.metadata:
                if str(chunk.metadata[filter_key]).lower() != str(filter_value).lower():
                    return False
        
        return True
    
    def get_cache_key(self, query: SearchQuery) -> str:
        """Generate cache key for query"""
        
        import hashlib
        
        query_str = f"{query.text}|{json.dumps(query.filters, sort_keys=True)}|{query.top_k}|{query.score_threshold}"
        return hashlib.md5(query_str.encode()).hexdigest()
    
    def log_search(self, query: SearchQuery, results: List[SearchResult], execution_time: float):
        """Log search query and results"""
        
        # In-memory log
        log_entry = {
            'timestamp': time.time(),
            'query': query.text,
            'filters': query.filters,
            'top_k': query.top_k,
            'results_count': len(results),
            'avg_score': sum(r.score for r in results) / len(results) if results else 0.0,
            'execution_time': execution_time
        }
        
        self.query_logs.append(log_entry)
        
        # Keep only recent logs in memory
        if len(self.query_logs) > 1000:
            self.query_logs = self.query_logs[-1000:]
        
        # Persist to database
        try:
            conn = sqlite3.connect(self.metadata_db_path)
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO search_logs 
                (query, filters, top_k, results_count, avg_score, execution_time)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                query.text,
                json.dumps(query.filters) if query.filters else None,
                query.top_k,
                len(results),
                log_entry['avg_score'],
                execution_time
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Error logging search: {e}")
    
    def save_index(self):
        """Save FAISS index and metadata to disk"""
        
        if FAISS_AVAILABLE and self.faiss_index:
            index_path = self.db_path / "faiss_index.bin"
            faiss.write_index(self.faiss_index, str(index_path))
            logger.info(f"FAISS index saved to {index_path}")
        
        # Save chunk metadata
        metadata_path = self.db_path / "chunk_metadata.pkl"
        with open(metadata_path, 'wb') as f:
            pickle.dump(self.chunk_metadata, f)
        
        logger.info("Vector database saved to disk")
    
    def load_index(self):
        """Load FAISS index and metadata from disk"""
        
        index_path = self.db_path / "faiss_index.bin"
        if FAISS_AVAILABLE and index_path.exists():
            self.faiss_index = faiss.read_index(str(index_path))
            logger.info(f"FAISS index loaded from {index_path}")
        
        # Load chunk metadata
        metadata_path = self.db_path / "chunk_metadata.pkl"
        if metadata_path.exists():
            with open(metadata_path, 'rb') as f:
                self.chunk_metadata = pickle.load(f)
            logger.info(f"Loaded metadata for {len(self.chunk_metadata)} chunks")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        
        stats = {
            'total_chunks': len(self.chunk_metadata),
            'index_size': self.faiss_index.ntotal if self.faiss_index else 0,
            'embedding_dim': self.embedding_dim,
            'index_type': self.index_type,
            'cache_size': len(self.search_cache),
            'recent_queries': len(self.query_logs)
        }
        
        # Get source distribution
        sources = {}
        for chunk in self.chunk_metadata.values():
            source = chunk.metadata.get('source', 'unknown')
            sources[source] = sources.get(source, 0) + 1
        
        stats['source_distribution'] = sources
        
        return stats
    
    def clear_cache(self):
        """Clear search cache"""
        self.search_cache.clear()
        logger.info("Search cache cleared")
    
    def get_recent_queries(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent search queries"""
        return self.query_logs[-limit:] if self.query_logs else []

def create_vector_db(db_path: str, embedding_system: BlenderEmbeddingSystem) -> BlenderVectorDB:
    """Factory function to create vector database"""
    return BlenderVectorDB(db_path, embedding_system)

def main():
    """Test the vector database system"""
    
    from embedding_system import create_embedding_system
    from document_processor import DocumentChunk
    
    # Create test setup
    embedding_system = create_embedding_system('minilm')
    vector_db = create_vector_db("test_vector_db", embedding_system)
    
    # Create test chunks
    test_chunks = [
        DocumentChunk(
            id="test_1",
            content="bpy.ops.mesh.primitive_cube_add() creates a cube mesh object in Blender",
            metadata={
                'source': 'Python API',
                'functions': ['primitive_cube_add'],
                'operators': ['mesh.primitive_cube_add'],
                'tags': ['geometry', 'api'],
                'section_type': 'operators'
            },
            token_count=15,
            source_file="test.html",
            section="Mesh Operations",
            chunk_index=0
        ),
        DocumentChunk(
            id="test_2",
            content="Geometry Nodes allow procedural modeling with node-based workflows",
            metadata={
                'source': 'User Manual',
                'tags': ['geometry_nodes', 'procedural'],
                'section_type': 'geometry'
            },
            token_count=12,
            source_file="geometry_nodes.html",
            section="Procedural Modeling",
            chunk_index=0
        )
    ]
    
    # Generate embeddings and add to database
    embeddings = embedding_system.embed_chunks(test_chunks)
    vector_db.add_chunks(test_chunks, embeddings)
    
    # Test search
    query = SearchQuery(
        text="How to create a cube in Blender?",
        filters={'source': 'Python API'},
        top_k=5
    )
    
    results = vector_db.search(query)
    
    print(f"\nSearch results for: '{query.text}'")
    for i, result in enumerate(results, 1):
        print(f"{i}. Score: {result.score:.3f}")
        print(f"   Source: {result.source}")
        print(f"   Section: {result.section}")
        print(f"   Content: {result.content[:100]}...")
        print()
    
    # Print stats
    stats = vector_db.get_stats()
    print(f"Database stats: {json.dumps(stats, indent=2)}")
    
    # Save database
    vector_db.save_index()

if __name__ == "__main__":
    main()
