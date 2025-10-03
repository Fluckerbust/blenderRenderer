#!/usr/bin/env python3
"""
Startup script for Blender Documentation RAG System
Handles initialization, configuration, and graceful startup
"""

import os
import sys
import time
import signal
import logging
from pathlib import Path
from typing import Optional

# Add the rag_system directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rag_system import create_rag_system, create_default_config, RAGConfig
from api_server import create_api_server

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('/app/logs/rag_system.log')
    ]
)
logger = logging.getLogger(__name__)

class RAGSystemManager:
    """Manages the complete RAG system lifecycle"""
    
    def __init__(self):
        self.rag_system = None
        self.api_server = None
        self.config = None
        self.shutdown_initiated = False
    
    def load_config(self) -> RAGConfig:
        """Load configuration from environment variables"""
        
        logger.info("Loading configuration from environment...")
        
        # Required paths
        api_docs_path = os.getenv("RAG_API_DOCS_PATH", "/app/docs/api")
        manual_docs_path = os.getenv("RAG_MANUAL_DOCS_PATH", "/app/docs/manual")
        db_path = os.getenv("RAG_DB_PATH", "/app/data")
        
        # Validate paths exist
        if not Path(api_docs_path).exists():
            logger.warning(f"API docs path does not exist: {api_docs_path}")
        
        if not Path(manual_docs_path).exists():
            logger.warning(f"Manual docs path does not exist: {manual_docs_path}")
        
        # Create database directory if needed
        Path(db_path).mkdir(parents=True, exist_ok=True)
        
        # Create default config
        config = create_default_config(api_docs_path, manual_docs_path, db_path)
        
        # Override with environment variables
        config.embedding_model = os.getenv("RAG_EMBEDDING_MODEL", config.embedding_model)
        config.chunk_size = int(os.getenv("RAG_CHUNK_SIZE", config.chunk_size))
        config.chunk_overlap = int(os.getenv("RAG_CHUNK_OVERLAP", config.chunk_overlap))
        config.default_top_k = int(os.getenv("RAG_DEFAULT_TOP_K", config.default_top_k))
        config.score_threshold = float(os.getenv("RAG_SCORE_THRESHOLD", config.score_threshold))
        config.batch_size = int(os.getenv("RAG_BATCH_SIZE", config.batch_size))
        config.max_workers = int(os.getenv("RAG_MAX_WORKERS", config.max_workers))
        
        # Cache settings
        config.enable_caching = os.getenv("RAG_ENABLE_CACHING", "true").lower() == "true"
        config.enable_hybrid_search = os.getenv("RAG_ENABLE_HYBRID_SEARCH", "false").lower() == "true"
        
        logger.info(f"Configuration loaded:")
        logger.info(f"  API docs: {config.api_docs_path}")
        logger.info(f"  Manual docs: {config.manual_docs_path}")
        logger.info(f"  Database: {config.db_path}")
        logger.info(f"  Embedding model: {config.embedding_model}")
        logger.info(f"  Chunk size: {config.chunk_size}")
        
        return config
    
    def pre_startup_checks(self) -> bool:
        """Perform pre-startup validation"""
        
        logger.info("Performing pre-startup checks...")
        
        checks_passed = True
        
        # Check documentation paths with detailed info
        api_path = Path(self.config.api_docs_path)
        manual_path = Path(self.config.manual_docs_path)
        
        logger.info("Checking documentation paths...")
        
        if not api_path.exists():
            logger.error(f"API documentation path not found: {self.config.api_docs_path}")
            checks_passed = False
        else:
            if api_path.is_file():
                logger.info(f"API docs: Single file - {api_path}")
            elif api_path.is_dir():
                try:
                    file_count = len(list(api_path.rglob("*.html")))
                    logger.info(f"API docs: Directory with {file_count} HTML files - {api_path}")
                except Exception as e:
                    logger.warning(f"Could not count API docs files: {e}")
            
        if not manual_path.exists():
            logger.error(f"Manual documentation path not found: {self.config.manual_docs_path}")
            checks_passed = False
        else:
            if manual_path.is_file():
                logger.info(f"Manual docs: Single file - {manual_path}")
                logger.warning("Manual docs is a single file - this may cause processing issues")
                logger.info("Consider mounting as: -v 'file.html:/app/docs/manual/manual.html'")
            elif manual_path.is_dir():
                try:
                    file_count = len(list(manual_path.rglob("*.html")))
                    logger.info(f"Manual docs: Directory with {file_count} HTML files - {manual_path}")
                except Exception as e:
                    logger.warning(f"Could not count manual docs files: {e}")
        
        # Check write permissions
        try:
            test_file = Path(self.config.db_path) / "test_write.tmp"
            test_file.write_text("test")
            test_file.unlink()
        except Exception as e:
            logger.error(f"No write permission to database directory: {e}")
            checks_passed = False
        
        # Check available memory (detailed logging)
        try:
            import psutil
            memory = psutil.virtual_memory()
            total_memory = memory.total / (1024**3)  # GB
            available_memory = memory.available / (1024**3)  # GB
            used_memory = memory.used / (1024**3)  # GB
            percent_used = memory.percent
            
            logger.info(f"Memory Status:")
            logger.info(f"  Total: {total_memory:.2f}GB")
            logger.info(f"  Used: {used_memory:.2f}GB ({percent_used:.1f}%)")
            logger.info(f"  Available: {available_memory:.2f}GB")
            
            if available_memory < 1.0:
                logger.warning(f"Low available memory: {available_memory:.1f}GB")
            elif available_memory > 8.0:
                logger.info(f"Excellent memory availability: {available_memory:.1f}GB")
        except ImportError:
            logger.info("psutil not available, skipping memory check")
        except Exception as e:
            logger.error(f"Error checking memory: {e}")
        
        if checks_passed:
            logger.info("Pre-startup checks passed")
        else:
            logger.error("Pre-startup checks failed")
        
        return checks_passed
    
    def initialize_rag_system(self) -> bool:
        """Initialize the RAG system with retries"""
        
        max_retries = 3
        retry_delay = 10
        
        for attempt in range(max_retries):
            try:
                logger.info(f"Initializing RAG system (attempt {attempt + 1}/{max_retries})...")
                
                # Create RAG system with detailed error catching
                try:
                    logger.info("Creating RAG system instance...")
                    self.rag_system = create_rag_system(self.config)
                    logger.info("RAG system instance created successfully")
                except Exception as create_error:
                    logger.error(f"Failed to create RAG system instance: {create_error}")
                    logger.error(f"Create error type: {type(create_error).__name__}")
                    import traceback
                    logger.error(f"Create error traceback: {traceback.format_exc()}")
                    raise create_error
                
                # Initialize with existing index if available
                try:
                    logger.info("Initializing RAG system components...")
                    if self.rag_system.initialize(force_rebuild=False):
                        logger.info("RAG system initialized successfully")
                        return True
                    else:
                        logger.error("RAG system initialization returned False")
                except Exception as init_error:
                    logger.error(f"Failed during RAG system initialization: {init_error}")
                    logger.error(f"Init error type: {type(init_error).__name__}")
                    import traceback
                    logger.error(f"Init error traceback: {traceback.format_exc()}")
                    raise init_error
                    
            except Exception as e:
                logger.error(f"RAG system initialization error (attempt {attempt + 1}): {e}")
                logger.error(f"Error type: {type(e).__name__}")
                import traceback
                logger.error(f"Full traceback: {traceback.format_exc()}")
            
            if attempt < max_retries - 1:
                logger.info(f"Retrying in {retry_delay} seconds...")
                time.sleep(retry_delay)
            
        return False
    
    def check_index_health(self) -> bool:
        """Check if the index needs rebuilding"""
        
        if not self.rag_system:
            return False
        
        try:
            stats = self.rag_system.get_system_stats()
            total_chunks = stats['database_stats'].get('total_chunks', 0)
            
            if total_chunks == 0:
                logger.info("No chunks found in index, rebuilding required")
                return False
            
            logger.info(f"Index contains {total_chunks} chunks")
            return True
            
        except Exception as e:
            logger.error(f"Error checking index health: {e}")
            return False
    
    def rebuild_index_if_needed(self) -> bool:
        """Rebuild index if necessary"""
        
        if self.check_index_health():
            return True
        
        logger.info("Rebuilding documentation index...")
        
        try:
            if self.rag_system.build_index():
                logger.info("Index rebuild completed successfully")
                return True
            else:
                logger.error("Index rebuild failed")
                return False
                
        except Exception as e:
            logger.error(f"Index rebuild error: {e}")
            return False
    
    def start_api_server(self):
        """Start the API server"""
        
        host = os.getenv("RAG_API_HOST", "0.0.0.0")
        port = int(os.getenv("RAG_API_PORT", "8000"))
        
        logger.info(f"Starting API server on {host}:{port}")
        
        try:
            logger.info("Creating API server instance...")
            self.api_server = create_api_server(self.config, host, port)
            logger.info("API server instance created successfully")
            
            logger.info("Starting API server (this will block)...")
            # This will block until shutdown
            self.api_server.run()
            
        except Exception as e:
            logger.error(f"Failed to start API server: {e}")
            logger.error(f"API server error type: {type(e).__name__}")
            import traceback
            logger.error(f"API server traceback: {traceback.format_exc()}")
            raise
    
    def setup_signal_handlers(self):
        """Setup graceful shutdown signal handlers"""
        
        def signal_handler(signum, frame):
            if not self.shutdown_initiated:
                logger.info(f"Received signal {signum}, initiating graceful shutdown...")
                self.shutdown_initiated = True
                self.shutdown()
                sys.exit(0)
        
        signal.signal(signal.SIGTERM, signal_handler)
        signal.signal(signal.SIGINT, signal_handler)
    
    def shutdown(self):
        """Graceful shutdown"""
        
        logger.info("Shutting down RAG system...")
        
        if self.rag_system:
            self.rag_system.shutdown()
        
        logger.info("Shutdown complete")
    
    def run(self):
        """Main run method"""
        
        logger.info("Starting Blender Documentation RAG System...")
        
        try:
            # Setup signal handlers
            self.setup_signal_handlers()
            
            # Load configuration
            self.config = self.load_config()
            
            # Pre-startup checks
            if not self.pre_startup_checks():
                logger.error("Pre-startup checks failed, aborting startup")
                sys.exit(1)
            
            # Initialize RAG system
            if not self.initialize_rag_system():
                logger.error("Failed to initialize RAG system")
                sys.exit(1)
            
            # Check and rebuild index if needed
            if not self.rebuild_index_if_needed():
                logger.error("Failed to ensure valid index")
                sys.exit(1)
            
            # Start API server (this blocks)
            self.start_api_server()
            
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        except Exception as e:
            logger.error(f"Unexpected error during startup: {e}")
            sys.exit(1)
        finally:
            self.shutdown()

def main():
    """Main entry point"""
    
    manager = RAGSystemManager()
    manager.run()

if __name__ == "__main__":
    main()
