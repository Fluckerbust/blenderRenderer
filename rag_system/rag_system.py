"""
Blender Documentation RAG System
Main orchestrator that combines document processing, embeddings, and vector search
Provides high-level interface for agents to query Blender documentation
"""

import os
import json
import time
import logging
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
from dataclasses import dataclass, asdict
import threading
from concurrent.futures import ThreadPoolExecutor

from document_processor import BlenderDocumentProcessor, DocumentChunk
from embedding_system import BlenderEmbeddingSystem, create_embedding_system, EmbeddingConfig
from vector_database import BlenderVectorDB, SearchQuery, SearchResult, create_vector_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class RAGResponse:
    """Response from RAG system with retrieved information"""
    query: str
    retrieved: List[Dict[str, Any]]
    total_results: int
    search_time: float
    sources_used: List[str]
    confidence_score: float
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class RAGConfig:
    """Configuration for RAG system"""
    # Paths
    api_docs_path: str
    manual_docs_path: str
    db_path: str
    cache_path: str
    
    # Processing settings
    chunk_size: int = 768
    chunk_overlap: int = 128
    
    # Embedding settings
    embedding_model: str = 'minilm'
    embedding_device: str = 'cpu'
    batch_size: int = 32
    
    # Search settings
    default_top_k: int = 10
    score_threshold: float = 0.3
    enable_caching: bool = True
    enable_hybrid_search: bool = False
    
    # Performance settings
    max_workers: int = 4
    index_rebuild_threshold: int = 1000

class BlenderRAGSystem:
    """Complete RAG system for Blender documentation"""
    
    def __init__(self, config: RAGConfig):
        self.config = config
        
        # Core components
        self.document_processor = None
        self.embedding_system = None
        self.vector_db = None
        
        # State management
        self.is_initialized = False
        self.is_indexing = False
        self.last_update = None
        
        # Performance tracking
        self.query_count = 0
        self.total_query_time = 0.0
        self.cache_hits = 0
        
        # Thread safety
        self.lock = threading.Lock()
        
        # Create necessary directories
        Path(self.config.db_path).mkdir(parents=True, exist_ok=True)
        Path(self.config.cache_path).mkdir(parents=True, exist_ok=True)
        
        logger.info("RAG system initialized with config")
    
    def initialize(self, force_rebuild: bool = False) -> bool:
        """Initialize all system components"""
        
        logger.info("Initializing Blender RAG system...")
        
        try:
            # Initialize document processor
            self.document_processor = BlenderDocumentProcessor(
                chunk_size=self.config.chunk_size,
                overlap=self.config.chunk_overlap
            )
            
            # Initialize embedding system
            self.embedding_system = create_embedding_system(
                model_name=self.config.embedding_model,
                device=self.config.embedding_device
            )
            
            # Initialize vector database
            self.vector_db = create_vector_db(
                self.config.db_path,
                self.embedding_system
            )
            
            # Load existing index or build new one
            if not force_rebuild:
                self.vector_db.load_index()
            
            if force_rebuild or self.vector_db.get_stats()['total_chunks'] == 0:
                logger.info("Building document index...")
                self.build_index()
            
            self.is_initialized = True
            self.last_update = time.time()
            
            logger.info("RAG system initialization complete")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize RAG system: {e}")
            return False
    
    def build_index(self) -> bool:
        """Build the complete document index"""
        
        if self.is_indexing:
            logger.warning("Index building already in progress")
            return False
        
        with self.lock:
            self.is_indexing = True
        
        try:
            logger.info("Starting document indexing process...")
            start_time = time.time()
            
            # Process documents
            chunks = self.document_processor.process_documentation_folders(
                self.config.api_docs_path,
                self.config.manual_docs_path
            )
            
            if not chunks:
                logger.error("No chunks generated from documents")
                return False
            
            logger.info(f"Generated {len(chunks)} chunks from documentation")
            
            # Generate embeddings in batches
            logger.info("Generating embeddings...")
            embeddings = self.embedding_system.embed_chunks(chunks)
            
            if not embeddings:
                logger.error("No embeddings generated")
                return False
            
            # Add to vector database
            logger.info("Adding chunks to vector database...")
            self.vector_db.add_chunks(chunks, embeddings)
            
            # Save index
            self.vector_db.save_index()
            
            # Save processed chunks for future use
            chunks_file = Path(self.config.cache_path) / "processed_chunks.json"
            self.document_processor.save_processed_chunks(chunks, str(chunks_file))
            
            build_time = time.time() - start_time
            logger.info(f"Index building complete in {build_time:.2f} seconds")
            
            return True
            
        except Exception as e:
            logger.error(f"Error building index: {e}")
            return False
        finally:
            with self.lock:
                self.is_indexing = False
    
    def query(self, 
              query_text: str, 
              filters: Optional[Dict[str, Any]] = None,
              top_k: int = None,
              score_threshold: float = None) -> RAGResponse:
        """Query the RAG system for relevant documentation"""
        
        if not self.is_initialized:
            raise RuntimeError("RAG system not initialized. Call initialize() first.")
        
        start_time = time.time()
        
        # Use defaults if not specified
        top_k = top_k or self.config.default_top_k
        score_threshold = score_threshold or self.config.score_threshold
        
        # Create search query
        search_query = SearchQuery(
            text=query_text,
            filters=filters,
            top_k=top_k,
            score_threshold=score_threshold,
            hybrid_search=self.config.enable_hybrid_search
        )
        
        # Perform search
        results = self.vector_db.search(search_query)
        
        # Process results
        retrieved_docs = []
        sources_used = set()
        confidence_scores = []
        
        for result in results:
            retrieved_docs.append({
                'source': result.source,
                'section': result.section,
                'content': result.content,
                'score': result.score,
                'metadata': result.metadata,
                'chunk_id': result.chunk_id
            })
            
            sources_used.add(result.source)
            confidence_scores.append(result.score)
        
        # Calculate overall confidence
        overall_confidence = sum(confidence_scores) / len(confidence_scores) if confidence_scores else 0.0
        
        search_time = time.time() - start_time
        
        # Update statistics
        with self.lock:
            self.query_count += 1
            self.total_query_time += search_time
        
        # Create response
        response = RAGResponse(
            query=query_text,
            retrieved=retrieved_docs,
            total_results=len(results),
            search_time=search_time,
            sources_used=list(sources_used),
            confidence_score=overall_confidence
        )
        
        return response
    
    def query_for_agent(self, agent_query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Special query interface designed for autonomous agents"""
        
        # Enhance query based on context
        enhanced_query = self.enhance_query_for_agent(agent_query, context)
        
        # Determine appropriate filters based on context
        filters = self.determine_filters_from_context(context)
        
        # Query with higher top_k for agents to get comprehensive information
        response = self.query(
            query_text=enhanced_query,
            filters=filters,
            top_k=15,  # More results for agents
            score_threshold=0.2  # Lower threshold for broader coverage
        )
        
        # Format response for agent consumption
        agent_response = {
            'query': agent_query,
            'enhanced_query': enhanced_query,
            'documentation': self.format_for_agent(response.retrieved),
            'sources': response.sources_used,
            'confidence': response.confidence_score,
            'search_metadata': {
                'total_results': response.total_results,
                'search_time': response.search_time,
                'filters_applied': filters
            }
        }
        
        return agent_response
    
    def enhance_query_for_agent(self, query: str, context: Optional[Dict[str, Any]]) -> str:
        """Enhance query with contextual information for better retrieval"""
        
        enhanced_parts = [query]
        
        if context:
            # Add capability context
            if 'agent_capabilities' in context:
                capabilities = context['agent_capabilities']
                if 'OBJECT_CREATION' in capabilities:
                    enhanced_parts.append("object creation mesh primitive")
                if 'MATERIAL_CREATION' in capabilities:
                    enhanced_parts.append("material shader node")
                if 'ANIMATION' in capabilities:
                    enhanced_parts.append("animation keyframe timeline")
                if 'PROCEDURAL_GENERATION' in capabilities:
                    enhanced_parts.append("geometry nodes procedural")
            
            # Add task context
            if 'task_type' in context:
                task_type = context['task_type']
                enhanced_parts.append(task_type)
            
            # Add specific requirements
            if 'requirements' in context:
                requirements = context['requirements']
                if 'objects' in requirements:
                    enhanced_parts.extend(requirements['objects'])
        
        return ' '.join(enhanced_parts)
    
    def determine_filters_from_context(self, context: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Determine search filters based on agent context"""
        
        if not context:
            return None
        
        filters = {}
        
        # Filter by capability focus
        if 'agent_capabilities' in context:
            capabilities = context['agent_capabilities']
            
            if len(capabilities) == 1:
                # Specialized agent - focus on relevant documentation
                capability = capabilities[0]
                if capability == 'MATERIAL_CREATION':
                    filters['tags'] = ['materials', 'shading']
                elif capability == 'ANIMATION':
                    filters['tags'] = ['animation']
                elif capability == 'PROCEDURAL_GENERATION':
                    filters['tags'] = ['geometry_nodes', 'procedural']
        
        # Filter by source preference
        if 'prefer_api' in context and context['prefer_api']:
            filters['source'] = 'Python API'
        elif 'prefer_manual' in context and context['prefer_manual']:
            filters['source'] = 'User Manual'
        
        return filters if filters else None
    
    def format_for_agent(self, retrieved_docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format retrieved documentation for agent consumption"""
        
        formatted_docs = []
        
        for doc in retrieved_docs:
            # Extract key information for agents
            formatted_doc = {
                'content': doc['content'],
                'source': doc['source'],
                'section': doc['section'],
                'relevance_score': doc['score'],
                'api_functions': doc['metadata'].get('functions', []),
                'api_operators': doc['metadata'].get('operators', []),
                'api_classes': doc['metadata'].get('classes', []),
                'tags': doc['metadata'].get('tags', []),
                'section_type': doc['metadata'].get('section_type', 'unknown')
            }
            
            # Add execution hints for agents
            if doc['metadata'].get('section_type') == 'operators':
                formatted_doc['execution_hint'] = 'Use bpy.ops operations'
            elif doc['metadata'].get('section_type') == 'types':
                formatted_doc['execution_hint'] = 'Access via bpy.types'
            elif doc['metadata'].get('section_type') == 'data':
                formatted_doc['execution_hint'] = 'Access via bpy.data'
            
            formatted_docs.append(formatted_doc)
        
        return formatted_docs
    
    def get_system_stats(self) -> Dict[str, Any]:
        """Get comprehensive system statistics"""
        
        db_stats = self.vector_db.get_stats() if self.vector_db else {}
        
        avg_query_time = (self.total_query_time / self.query_count) if self.query_count > 0 else 0.0
        
        return {
            'system_status': {
                'initialized': self.is_initialized,
                'indexing': self.is_indexing,
                'last_update': self.last_update
            },
            'database_stats': db_stats,
            'performance_stats': {
                'total_queries': self.query_count,
                'average_query_time': avg_query_time,
                'cache_hits': self.cache_hits,
                'cache_hit_rate': (self.cache_hits / self.query_count) if self.query_count > 0 else 0.0
            },
            'configuration': {
                'chunk_size': self.config.chunk_size,
                'embedding_model': self.config.embedding_model,
                'default_top_k': self.config.default_top_k,
                'score_threshold': self.config.score_threshold
            }
        }
    
    def health_check(self) -> Dict[str, Any]:
        """Perform system health check"""
        
        health_status = {
            'overall_status': 'healthy',
            'components': {},
            'issues': []
        }
        
        # Check initialization
        if not self.is_initialized:
            health_status['overall_status'] = 'unhealthy'
            health_status['issues'].append('System not initialized')
        
        # Check document processor
        if self.document_processor:
            health_status['components']['document_processor'] = 'healthy'
        else:
            health_status['components']['document_processor'] = 'unhealthy'
            health_status['issues'].append('Document processor not available')
        
        # Check embedding system
        if self.embedding_system:
            health_status['components']['embedding_system'] = 'healthy'
        else:
            health_status['components']['embedding_system'] = 'unhealthy'
            health_status['issues'].append('Embedding system not available')
        
        # Check vector database
        if self.vector_db:
            db_stats = self.vector_db.get_stats()
            if db_stats['total_chunks'] > 0:
                health_status['components']['vector_database'] = 'healthy'
            else:
                health_status['components']['vector_database'] = 'degraded'
                health_status['issues'].append('Vector database has no indexed chunks')
        else:
            health_status['components']['vector_database'] = 'unhealthy'
            health_status['issues'].append('Vector database not available')
        
        # Check paths
        if not Path(self.config.api_docs_path).exists():
            health_status['issues'].append(f'API docs path not found: {self.config.api_docs_path}')
        
        if not Path(self.config.manual_docs_path).exists():
            health_status['issues'].append(f'Manual docs path not found: {self.config.manual_docs_path}')
        
        # Overall status
        if health_status['issues']:
            if len(health_status['issues']) > 2:
                health_status['overall_status'] = 'unhealthy'
            else:
                health_status['overall_status'] = 'degraded'
        
        return health_status
    
    def clear_cache(self):
        """Clear all caches"""
        if self.vector_db:
            self.vector_db.clear_cache()
        
        with self.lock:
            self.cache_hits = 0
        
        logger.info("All caches cleared")
    
    def shutdown(self):
        """Graceful shutdown of the RAG system"""
        
        logger.info("Shutting down RAG system...")
        
        if self.vector_db:
            self.vector_db.save_index()
        
        # Reset state
        self.is_initialized = False
        
        logger.info("RAG system shutdown complete")

def create_rag_system(config: RAGConfig) -> BlenderRAGSystem:
    """Factory function to create RAG system"""
    return BlenderRAGSystem(config)

def create_default_config(api_docs_path: str, manual_docs_path: str, db_path: str) -> RAGConfig:
    """Create default RAG configuration"""
    
    return RAGConfig(
        api_docs_path=api_docs_path,
        manual_docs_path=manual_docs_path,
        db_path=db_path,
        cache_path=os.path.join(db_path, "cache"),
        chunk_size=768,
        chunk_overlap=128,
        embedding_model='minilm',
        embedding_device='cpu',
        default_top_k=10,
        score_threshold=0.3,
        enable_caching=True
    )

def main():
    """Test the complete RAG system"""
    
    # Create configuration
    config = create_default_config(
        api_docs_path="blender_python_reference_4_5",
        manual_docs_path="blender_manual_v450_en.html",
        db_path="rag_database"
    )
    
    # Create and initialize RAG system
    rag_system = create_rag_system(config)
    
    if not rag_system.initialize():
        print("Failed to initialize RAG system")
        return
    
    # Test queries
    test_queries = [
        "How to create a cube in Blender using Python?",
        "Geometry Nodes scatter objects tutorial",
        "bpy.ops.mesh.primitive_cube_add parameters",
        "Animation keyframes with Python API"
    ]
    
    print("=" * 60)
    print("BLENDER DOCUMENTATION RAG SYSTEM TEST")
    print("=" * 60)
    
    for query in test_queries:
        print(f"\nQuery: {query}")
        print("-" * 40)
        
        # Regular query
        response = rag_system.query(query, top_k=3)
        
        print(f"Results: {response.total_results}")
        print(f"Search time: {response.search_time:.3f}s")
        print(f"Confidence: {response.confidence_score:.3f}")
        print(f"Sources: {', '.join(response.sources_used)}")
        
        for i, doc in enumerate(response.retrieved[:2], 1):
            print(f"\n{i}. {doc['source']} - {doc['section']}")
            print(f"   Score: {doc['score']:.3f}")
            print(f"   Content: {doc['content'][:150]}...")
        
        # Agent query
        print(f"\n--- Agent Query Format ---")
        agent_response = rag_system.query_for_agent(query, {
            'agent_capabilities': ['OBJECT_CREATION'],
            'task_type': 'modeling'
        })
        
        print(f"Enhanced query: {agent_response['enhanced_query']}")
        print(f"Documentation entries: {len(agent_response['documentation'])}")
        
        if agent_response['documentation']:
            doc = agent_response['documentation'][0]
            print(f"Top result: {doc['section']} (score: {doc['relevance_score']:.3f})")
            if doc['api_functions']:
                print(f"API functions: {', '.join(doc['api_functions'][:3])}")
    
    # System stats
    print(f"\n" + "=" * 60)
    print("SYSTEM STATISTICS")
    print("=" * 60)
    
    stats = rag_system.get_system_stats()
    print(json.dumps(stats, indent=2))
    
    # Health check
    health = rag_system.health_check()
    print(f"\nHealth Status: {health['overall_status']}")
    if health['issues']:
        print(f"Issues: {', '.join(health['issues'])}")
    
    # Shutdown
    rag_system.shutdown()

if __name__ == "__main__":
    main()
