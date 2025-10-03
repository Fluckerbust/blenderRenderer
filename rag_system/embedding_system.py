"""
Embedding System for Blender Documentation RAG
Uses transformer models optimized for technical documentation
Supports multiple embedding models with fallback options
"""

import os
import json
import time
import logging
from typing import List, Dict, Any, Optional, Union
from pathlib import Path
import numpy as np
from dataclasses import dataclass

try:
    from sentence_transformers import SentenceTransformer
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    SENTENCE_TRANSFORMERS_AVAILABLE = False
    print("Warning: sentence-transformers not available")

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("Warning: openai not available")

try:
    from transformers import AutoTokenizer, AutoModel
    import torch
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("Warning: transformers not available")

from document_processor import DocumentChunk

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class EmbeddingConfig:
    """Configuration for embedding models"""
    model_name: str
    model_type: str  # 'sentence_transformer', 'openai', 'huggingface'
    embedding_dim: int
    max_length: int = 512
    batch_size: int = 32
    device: str = 'cpu'

class BlenderEmbeddingSystem:
    """Handles embedding generation for Blender documentation"""
    
    def __init__(self, config: EmbeddingConfig):
        self.config = config
        self.model = None
        self.tokenizer = None
        
        # Available model configurations
        self.model_configs = {
            'minilm': EmbeddingConfig(
                model_name='sentence-transformers/all-MiniLM-L6-v2',
                model_type='sentence_transformer',
                embedding_dim=384,
                max_length=512
            ),
            'codebert': EmbeddingConfig(
                model_name='microsoft/codebert-base',
                model_type='huggingface',
                embedding_dim=768,
                max_length=512
            ),
            'mpnet': EmbeddingConfig(
                model_name='sentence-transformers/all-mpnet-base-v2',
                model_type='sentence_transformer',
                embedding_dim=768,
                max_length=514
            ),
            'openai_ada': EmbeddingConfig(
                model_name='text-embedding-ada-002',
                model_type='openai',
                embedding_dim=1536,
                max_length=8192
            ),
            'technical_bert': EmbeddingConfig(
                model_name='sentence-transformers/allenai-specter',
                model_type='sentence_transformer',
                embedding_dim=768,
                max_length=512
            )
        }
        
        self.load_model()
    
    def load_model(self):
        """Load the specified embedding model"""
        
        logger.info(f"Loading embedding model: {self.config.model_name}")
        
        try:
            if self.config.model_type == 'sentence_transformer' and SENTENCE_TRANSFORMERS_AVAILABLE:
                self.model = SentenceTransformer(self.config.model_name)
                if torch.cuda.is_available() and self.config.device == 'cuda':
                    self.model = self.model.to('cuda')
                logger.info("Sentence transformer model loaded successfully")
                
            elif self.config.model_type == 'openai' and OPENAI_AVAILABLE:
                # OpenAI API doesn't require loading a local model
                openai.api_key = os.getenv('OPENAI_API_KEY')
                if not openai.api_key:
                    raise ValueError("OPENAI_API_KEY environment variable not set")
                logger.info("OpenAI API configured successfully")
                
            elif self.config.model_type == 'huggingface' and TRANSFORMERS_AVAILABLE:
                self.tokenizer = AutoTokenizer.from_pretrained(self.config.model_name)
                self.model = AutoModel.from_pretrained(self.config.model_name)
                if torch.cuda.is_available() and self.config.device == 'cuda':
                    self.model = self.model.to('cuda')
                logger.info("Hugging Face model loaded successfully")
                
            else:
                raise ValueError(f"Model type {self.config.model_type} not available or dependencies missing")
                
        except Exception as e:
            logger.error(f"Failed to load model {self.config.model_name}: {e}")
            self.fallback_to_available_model()
    
    def fallback_to_available_model(self):
        """Fallback to an available model if primary model fails"""
        
        logger.info("Attempting to load fallback model...")
        
        # Try sentence transformers first (most reliable for this use case)
        if SENTENCE_TRANSFORMERS_AVAILABLE:
            try:
                self.config = self.model_configs['minilm']
                self.model = SentenceTransformer(self.config.model_name)
                logger.info("Loaded fallback MiniLM model")
                return
            except Exception as e:
                logger.error(f"Fallback MiniLM failed: {e}")
        
        # Try a simple embedding fallback
        logger.warning("Using simple TF-IDF fallback embeddings")
        self.config.model_type = 'tfidf_fallback'
        self.config.embedding_dim = 300
        self._init_tfidf_fallback()
    
    def _init_tfidf_fallback(self):
        """Initialize simple TF-IDF based embeddings as fallback"""
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.decomposition import TruncatedSVD
            
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=5000,
                stop_words='english',
                ngram_range=(1, 2)
            )
            self.svd_reducer = TruncatedSVD(n_components=300)
            self.tfidf_fitted = False
            logger.info("TF-IDF fallback system initialized")
            
        except ImportError:
            logger.error("scikit-learn not available for TF-IDF fallback")
            raise
    
    def embed_chunks(self, chunks: List[DocumentChunk]) -> Dict[str, np.ndarray]:
        """Generate embeddings for document chunks"""
        
        logger.info(f"Generating embeddings for {len(chunks)} chunks")
        
        if not chunks:
            return {}
        
        # Prepare texts for embedding
        texts = []
        chunk_ids = []
        
        for chunk in chunks:
            # Enhance text with metadata for better embeddings
            enhanced_text = self.enhance_text_for_embedding(chunk)
            texts.append(enhanced_text)
            chunk_ids.append(chunk.id)
        
        # Generate embeddings based on model type
        if self.config.model_type == 'sentence_transformer':
            embeddings = self._embed_with_sentence_transformer(texts)
        elif self.config.model_type == 'openai':
            embeddings = self._embed_with_openai(texts)
        elif self.config.model_type == 'huggingface':
            embeddings = self._embed_with_huggingface(texts)
        elif self.config.model_type == 'tfidf_fallback':
            embeddings = self._embed_with_tfidf(texts)
        else:
            raise ValueError(f"Unknown model type: {self.config.model_type}")
        
        # Create mapping
        embedding_dict = {}
        for chunk_id, embedding in zip(chunk_ids, embeddings):
            embedding_dict[chunk_id] = embedding
        
        logger.info(f"Generated {len(embedding_dict)} embeddings")
        return embedding_dict
    
    def enhance_text_for_embedding(self, chunk: DocumentChunk) -> str:
        """Enhance chunk text with metadata for better embeddings"""
        
        enhanced_parts = []
        
        # Add section/title information
        if chunk.section and chunk.section != 'Unknown':
            enhanced_parts.append(f"Section: {chunk.section}")
        
        # Add source type
        source = chunk.metadata.get('source', '')
        if source:
            enhanced_parts.append(f"Source: {source}")
        
        # Add specific API functions/classes if available
        functions = chunk.metadata.get('functions', [])
        if functions:
            enhanced_parts.append(f"Functions: {', '.join(functions[:3])}")
        
        operators = chunk.metadata.get('operators', [])
        if operators:
            enhanced_parts.append(f"Operators: {', '.join(operators[:3])}")
        
        classes = chunk.metadata.get('classes', [])
        if classes:
            enhanced_parts.append(f"Classes: {', '.join(classes[:3])}")
        
        # Add tags
        tags = chunk.metadata.get('tags', [])
        if tags:
            enhanced_parts.append(f"Tags: {', '.join(tags)}")
        
        # Combine with main content
        enhanced_text = ' | '.join(enhanced_parts)
        if enhanced_text:
            enhanced_text += ' | ' + chunk.content
        else:
            enhanced_text = chunk.content
        
        # Truncate if too long
        if len(enhanced_text) > self.config.max_length * 4:  # Rough character limit
            enhanced_text = enhanced_text[:self.config.max_length * 4]
        
        return enhanced_text
    
    def _embed_with_sentence_transformer(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings using sentence transformers"""
        
        embeddings = []
        
        # Process in batches
        for i in range(0, len(texts), self.config.batch_size):
            batch = texts[i:i + self.config.batch_size]
            
            try:
                batch_embeddings = self.model.encode(
                    batch,
                    batch_size=len(batch),
                    show_progress_bar=False,
                    convert_to_numpy=True
                )
                embeddings.append(batch_embeddings)
                
            except Exception as e:
                logger.error(f"Error processing batch {i//self.config.batch_size}: {e}")
                # Create zero embeddings for failed batch
                zero_embeddings = np.zeros((len(batch), self.config.embedding_dim))
                embeddings.append(zero_embeddings)
        
        return np.vstack(embeddings)
    
    def _embed_with_openai(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings using OpenAI API"""
        
        embeddings = []
        
        for i in range(0, len(texts), self.config.batch_size):
            batch = texts[i:i + self.config.batch_size]
            
            try:
                response = openai.Embedding.create(
                    model=self.config.model_name,
                    input=batch
                )
                
                batch_embeddings = []
                for item in response['data']:
                    batch_embeddings.append(item['embedding'])
                
                embeddings.extend(batch_embeddings)
                
                # Rate limiting
                time.sleep(0.1)
                
            except Exception as e:
                logger.error(f"OpenAI API error for batch {i//self.config.batch_size}: {e}")
                # Create zero embeddings for failed batch
                zero_embeddings = np.zeros((len(batch), self.config.embedding_dim))
                embeddings.extend(zero_embeddings.tolist())
        
        return np.array(embeddings)
    
    def _embed_with_huggingface(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings using Hugging Face transformers"""
        
        embeddings = []
        
        for i in range(0, len(texts), self.config.batch_size):
            batch = texts[i:i + self.config.batch_size]
            
            try:
                # Tokenize
                encoded = self.tokenizer(
                    batch,
                    padding=True,
                    truncation=True,
                    max_length=self.config.max_length,
                    return_tensors='pt'
                )
                
                if self.config.device == 'cuda':
                    encoded = {k: v.to('cuda') for k, v in encoded.items()}
                
                # Generate embeddings
                with torch.no_grad():
                    outputs = self.model(**encoded)
                    # Use CLS token or mean pooling
                    batch_embeddings = outputs.last_hidden_state.mean(dim=1)
                    batch_embeddings = batch_embeddings.cpu().numpy()
                
                embeddings.append(batch_embeddings)
                
            except Exception as e:
                logger.error(f"Error processing batch {i//self.config.batch_size}: {e}")
                zero_embeddings = np.zeros((len(batch), self.config.embedding_dim))
                embeddings.append(zero_embeddings)
        
        return np.vstack(embeddings)
    
    def _embed_with_tfidf(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings using TF-IDF fallback"""
        
        if not self.tfidf_fitted:
            # Fit on all texts
            logger.info("Fitting TF-IDF vectorizer on corpus...")
            tfidf_matrix = self.tfidf_vectorizer.fit_transform(texts)
            embeddings = self.svd_reducer.fit_transform(tfidf_matrix)
            self.tfidf_fitted = True
        else:
            # Transform new texts
            tfidf_matrix = self.tfidf_vectorizer.transform(texts)
            embeddings = self.svd_reducer.transform(tfidf_matrix)
        
        return embeddings.astype(np.float32)
    
    def embed_query(self, query: str) -> np.ndarray:
        """Generate embedding for a single query"""
        
        if self.config.model_type == 'sentence_transformer':
            return self.model.encode([query], convert_to_numpy=True)[0]
        
        elif self.config.model_type == 'openai':
            try:
                response = openai.Embedding.create(
                    model=self.config.model_name,
                    input=[query]
                )
                return np.array(response['data'][0]['embedding'])
            except Exception as e:
                logger.error(f"OpenAI embedding error: {e}")
                return np.zeros(self.config.embedding_dim)
        
        elif self.config.model_type == 'huggingface':
            encoded = self.tokenizer(
                [query],
                padding=True,
                truncation=True,
                max_length=self.config.max_length,
                return_tensors='pt'
            )
            
            if self.config.device == 'cuda':
                encoded = {k: v.to('cuda') for k, v in encoded.items()}
            
            with torch.no_grad():
                outputs = self.model(**encoded)
                embedding = outputs.last_hidden_state.mean(dim=1)[0]
                return embedding.cpu().numpy()
        
        elif self.config.model_type == 'tfidf_fallback':
            if not self.tfidf_fitted:
                logger.error("TF-IDF not fitted yet")
                return np.zeros(self.config.embedding_dim)
            
            tfidf_vector = self.tfidf_vectorizer.transform([query])
            embedding = self.svd_reducer.transform(tfidf_vector)
            return embedding[0].astype(np.float32)
        
        else:
            raise ValueError(f"Unknown model type: {self.config.model_type}")
    
    def get_embedding_info(self) -> Dict[str, Any]:
        """Get information about the current embedding model"""
        
        return {
            'model_name': self.config.model_name,
            'model_type': self.config.model_type,
            'embedding_dim': self.config.embedding_dim,
            'max_length': self.config.max_length,
            'batch_size': self.config.batch_size,
            'device': self.config.device,
            'available_models': list(self.model_configs.keys())
        }

def create_embedding_system(model_name: str = 'minilm', device: str = 'cpu') -> BlenderEmbeddingSystem:
    """Factory function to create embedding system"""
    
    # Define model configurations
    model_configs = {
        'minilm': EmbeddingConfig(
            model_name='sentence-transformers/all-MiniLM-L6-v2',
            model_type='sentence_transformer',
            embedding_dim=384,
            max_length=512,
            device=device
        ),
        'codebert': EmbeddingConfig(
            model_name='microsoft/codebert-base',
            model_type='huggingface',
            embedding_dim=768,
            max_length=512,
            device=device
        ),
        'openai_ada': EmbeddingConfig(
            model_name='text-embedding-ada-002',
            model_type='openai',
            embedding_dim=1536,
            max_length=8192,
            device=device
        )
    }
    
    if model_name in model_configs:
        config = model_configs[model_name]
    else:
        # Create custom config
        config = EmbeddingConfig(
            model_name=model_name,
            model_type='sentence_transformer',  # Default
            embedding_dim=384,
            device=device
        )
    
    return BlenderEmbeddingSystem(config)

def main():
    """Test the embedding system"""
    
    from document_processor import BlenderDocumentProcessor
    
    # Create sample chunks
    processor = BlenderDocumentProcessor()
    
    # Create test chunks
    test_chunks = [
        DocumentChunk(
            id="test_1",
            content="bpy.ops.mesh.primitive_cube_add() creates a cube mesh object in Blender",
            metadata={
                'source': 'Python API',
                'functions': ['primitive_cube_add'],
                'operators': ['mesh.primitive_cube_add'],
                'tags': ['geometry', 'api']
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
                'tags': ['geometry_nodes', 'procedural']
            },
            token_count=12,
            source_file="geometry_nodes.html",
            section="Procedural Modeling",
            chunk_index=0
        )
    ]
    
    # Test embedding system
    embedding_system = create_embedding_system('minilm')
    print(f"Embedding system info: {embedding_system.get_embedding_info()}")
    
    # Generate embeddings
    embeddings = embedding_system.embed_chunks(test_chunks)
    
    print(f"\nGenerated embeddings for {len(embeddings)} chunks")
    for chunk_id, embedding in embeddings.items():
        print(f"Chunk {chunk_id}: embedding shape {embedding.shape}")
    
    # Test query embedding
    query = "How to create a cube in Blender?"
    query_embedding = embedding_system.embed_query(query)
    print(f"\nQuery embedding shape: {query_embedding.shape}")

if __name__ == "__main__":
    main()
