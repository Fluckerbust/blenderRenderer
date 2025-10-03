"""
REST API server for Blender Documentation RAG System
Provides HTTP endpoints for querying documentation and health monitoring
Designed for integration with autonomous agents and external systems
"""

import os
import json
from typing import Dict, Any, Optional, List
from datetime import datetime
import asyncio
import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import logging

from rag_system import BlenderRAGSystem, RAGConfig, create_rag_system, create_default_config

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models for API requests/responses
class QueryRequest(BaseModel):
    query: str = Field(..., description="Query text to search documentation")
    filters: Optional[Dict[str, Any]] = Field(None, description="Optional filters for search")
    top_k: Optional[int] = Field(10, description="Number of results to return", ge=1, le=50)
    score_threshold: Optional[float] = Field(0.3, description="Minimum similarity score", ge=0.0, le=1.0)

class AgentQueryRequest(BaseModel):
    query: str = Field(..., description="Agent query text")
    context: Optional[Dict[str, Any]] = Field(None, description="Agent context information")
    agent_id: Optional[str] = Field(None, description="Unique agent identifier")
    session_id: Optional[str] = Field(None, description="Session identifier for tracking")

class QueryResponse(BaseModel):
    query: str
    retrieved: List[Dict[str, Any]]
    total_results: int
    search_time: float
    sources_used: List[str]
    confidence_score: float
    timestamp: datetime

class AgentQueryResponse(BaseModel):
    query: str
    enhanced_query: str
    documentation: List[Dict[str, Any]]
    sources: List[str]
    confidence: float
    search_metadata: Dict[str, Any]
    timestamp: datetime

class SystemStats(BaseModel):
    system_status: Dict[str, Any]
    database_stats: Dict[str, Any]
    performance_stats: Dict[str, Any]
    configuration: Dict[str, Any]

class HealthStatus(BaseModel):
    overall_status: str
    components: Dict[str, str]
    issues: List[str]
    timestamp: datetime

class IndexRebuildRequest(BaseModel):
    force_rebuild: bool = Field(True, description="Force complete index rebuild")
    api_docs_path: Optional[str] = Field(None, description="Override API docs path")
    manual_docs_path: Optional[str] = Field(None, description="Override manual docs path")

# Global RAG system instance
rag_system: Optional[BlenderRAGSystem] = None

class RAGAPIServer:
    """FastAPI server for RAG system"""
    
    def __init__(self, config: RAGConfig, host: str = "0.0.0.0", port: int = 8000):
        self.config = config
        self.host = host
        self.port = port
        
        # Create FastAPI app
        self.app = FastAPI(
            title="Blender Documentation RAG API",
            description="Retrieval-Augmented Generation API for Blender Python API and User Manual",
            version="1.0.0"
        )
        
        # Add CORS middleware
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        
        # Setup routes
        self.setup_routes()
        
        # Request tracking
        self.request_count = 0
        self.error_count = 0
    
    def setup_routes(self):
        """Setup all API routes"""
        
        @self.app.on_event("startup")
        async def startup_event():
            """Initialize RAG system on startup"""
            global rag_system
            
            logger.info("=== RAG API SERVER STARTUP ===")
            logger.info("Starting RAG API server...")
            
            try:
                logger.info("Creating RAG system instance...")
                rag_system = create_rag_system(self.config)
                logger.info("RAG system instance created successfully")
                
                logger.info("Initializing RAG system components...")
                if not rag_system.initialize():
                    logger.error("Failed to initialize RAG system - initialize() returned False")
                    raise RuntimeError("RAG system initialization failed")
                
                logger.info("RAG system initialized successfully")
                logger.info("=== RAG API SERVER STARTUP COMPLETE ===")
                
            except Exception as e:
                logger.error(f"Startup error: {e}")
                logger.error(f"Startup error type: {type(e).__name__}")
                import traceback
                logger.error(f"Startup error traceback: {traceback.format_exc()}")
                raise
        
        @self.app.on_event("shutdown")
        async def shutdown_event():
            """Cleanup on shutdown"""
            global rag_system
            
            logger.info("Shutting down RAG API server...")
            
            if rag_system:
                rag_system.shutdown()
            
            logger.info("RAG API server shutdown complete")
        
        @self.app.get("/", tags=["Root"])
        async def root():
            """Root endpoint with basic information"""
            return {
                "service": "Blender Documentation RAG API",
                "version": "1.0.0",
                "status": "running",
                "endpoints": {
                    "query": "/query",
                    "agent_query": "/agent/query",
                    "health": "/health",
                    "stats": "/stats",
                    "rebuild": "/admin/rebuild"
                }
            }
        
        @self.app.post("/query", response_model=QueryResponse, tags=["Search"])
        async def query_documentation(request: QueryRequest):
            """Query Blender documentation"""
            
            if not rag_system or not rag_system.is_initialized:
                raise HTTPException(status_code=503, detail="RAG system not initialized")
            
            self.request_count += 1
            
            try:
                # Perform query
                response = rag_system.query(
                    query_text=request.query,
                    filters=request.filters,
                    top_k=request.top_k,
                    score_threshold=request.score_threshold
                )
                
                # Convert to API response
                api_response = QueryResponse(
                    query=response.query,
                    retrieved=response.retrieved,
                    total_results=response.total_results,
                    search_time=response.search_time,
                    sources_used=response.sources_used,
                    confidence_score=response.confidence_score,
                    timestamp=datetime.now()
                )
                
                return api_response
                
            except Exception as e:
                self.error_count += 1
                logger.error(f"Query error: {e}")
                raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")
        
        @self.app.post("/agent/query", response_model=AgentQueryResponse, tags=["Agent"])
        async def agent_query_documentation(request: AgentQueryRequest):
            """Specialized query endpoint for autonomous agents"""
            
            if not rag_system or not rag_system.is_initialized:
                raise HTTPException(status_code=503, detail="RAG system not initialized")
            
            self.request_count += 1
            
            try:
                # Log agent query for tracking
                logger.info(f"Agent query from {request.agent_id}: {request.query}")
                
                # Perform agent query
                response = rag_system.query_for_agent(
                    agent_query=request.query,
                    context=request.context
                )
                
                # Convert to API response
                api_response = AgentQueryResponse(
                    query=response['query'],
                    enhanced_query=response['enhanced_query'],
                    documentation=response['documentation'],
                    sources=response['sources'],
                    confidence=response['confidence'],
                    search_metadata=response['search_metadata'],
                    timestamp=datetime.now()
                )
                
                return api_response
                
            except Exception as e:
                self.error_count += 1
                logger.error(f"Agent query error: {e}")
                raise HTTPException(status_code=500, detail=f"Agent query failed: {str(e)}")
        
        @self.app.get("/health", response_model=HealthStatus, tags=["Health"])
        async def health_check():
            """System health check"""
            
            try:
                if not rag_system:
                    return HealthStatus(
                        overall_status="unhealthy",
                        components={"rag_system": "not_initialized"},
                        issues=["RAG system not initialized"],
                        timestamp=datetime.now()
                    )
                
                health = rag_system.health_check()
                
                return HealthStatus(
                    overall_status=health['overall_status'],
                    components=health['components'],
                    issues=health['issues'],
                    timestamp=datetime.now()
                )
                
            except Exception as e:
                logger.error(f"Health check error: {e}")
                return HealthStatus(
                    overall_status="unhealthy",
                    components={"health_check": "failed"},
                    issues=[f"Health check failed: {str(e)}"],
                    timestamp=datetime.now()
                )
        
        @self.app.get("/stats", response_model=SystemStats, tags=["Health"])
        async def get_system_stats():
            """Get comprehensive system statistics"""
            
            if not rag_system:
                raise HTTPException(status_code=503, detail="RAG system not initialized")
            
            try:
                stats = rag_system.get_system_stats()
                
                # Add API server stats
                stats['api_stats'] = {
                    'total_requests': self.request_count,
                    'error_count': self.error_count,
                    'error_rate': (self.error_count / self.request_count) if self.request_count > 0 else 0.0
                }
                
                return SystemStats(**stats)
                
            except Exception as e:
                logger.error(f"Stats error: {e}")
                raise HTTPException(status_code=500, detail=f"Failed to get stats: {str(e)}")
        
        @self.app.post("/admin/rebuild", tags=["Admin"])
        async def rebuild_index(request: IndexRebuildRequest, background_tasks: BackgroundTasks):
            """Rebuild the documentation index"""
            
            if not rag_system:
                raise HTTPException(status_code=503, detail="RAG system not initialized")
            
            if rag_system.is_indexing:
                raise HTTPException(status_code=409, detail="Index rebuild already in progress")
            
            # Update paths if provided
            if request.api_docs_path:
                rag_system.config.api_docs_path = request.api_docs_path
            if request.manual_docs_path:
                rag_system.config.manual_docs_path = request.manual_docs_path
            
            # Start rebuild in background
            background_tasks.add_task(self._rebuild_index_task, request.force_rebuild)
            
            return {
                "message": "Index rebuild started",
                "force_rebuild": request.force_rebuild,
                "timestamp": datetime.now()
            }
        
        @self.app.post("/admin/clear-cache", tags=["Admin"])
        async def clear_cache():
            """Clear all system caches"""
            
            if not rag_system:
                raise HTTPException(status_code=503, detail="RAG system not initialized")
            
            try:
                rag_system.clear_cache()
                
                return {
                    "message": "Cache cleared successfully",
                    "timestamp": datetime.now()
                }
                
            except Exception as e:
                logger.error(f"Cache clear error: {e}")
                raise HTTPException(status_code=500, detail=f"Failed to clear cache: {str(e)}")
        
        # Custom middleware for request logging
        @self.app.middleware("http")
        async def log_requests(request, call_next):
            """Log all requests"""
            
            start_time = datetime.now()
            
            response = await call_next(request)
            
            process_time = (datetime.now() - start_time).total_seconds()
            
            logger.info(
                f"{request.method} {request.url.path} - "
                f"Status: {response.status_code} - "
                f"Time: {process_time:.3f}s"
            )
            
            return response
    
    async def _rebuild_index_task(self, force_rebuild: bool):
        """Background task for index rebuilding"""
        
        try:
            logger.info("Starting background index rebuild...")
            
            success = rag_system.build_index() if force_rebuild else rag_system.initialize(force_rebuild=False)
            
            if success:
                logger.info("Background index rebuild completed successfully")
            else:
                logger.error("Background index rebuild failed")
                
        except Exception as e:
            logger.error(f"Background index rebuild error: {e}")
    
    def run(self):
        """Run the API server"""
        
        logger.info(f"=== STARTING RAG API SERVER ===")
        logger.info(f"Host: {self.host}")
        logger.info(f"Port: {self.port}")
        logger.info(f"FastAPI app configured: {self.app is not None}")
        
        try:
            logger.info("Calling uvicorn.run()...")
            uvicorn.run(
                self.app,
                host=self.host,
                port=self.port,
                log_level="info"
            )
            logger.info("uvicorn.run() completed normally")
        except Exception as e:
            logger.error(f"uvicorn.run() failed: {e}")
            logger.error(f"uvicorn error type: {type(e).__name__}")
            import traceback
            logger.error(f"uvicorn error traceback: {traceback.format_exc()}")
            raise

def create_api_server(config: RAGConfig, host: str = "0.0.0.0", port: int = 8000) -> RAGAPIServer:
    """Factory function to create API server"""
    return RAGAPIServer(config, host, port)

def main():
    """Main entry point for API server"""
    
    # Create configuration from environment variables or defaults
    api_docs_path = os.getenv("RAG_API_DOCS_PATH", "blender_python_reference_4_5")
    manual_docs_path = os.getenv("RAG_MANUAL_DOCS_PATH", "blender_manual_v450_en.html")
    db_path = os.getenv("RAG_DB_PATH", "rag_database")
    
    config = create_default_config(api_docs_path, manual_docs_path, db_path)
    
    # Override config from environment
    config.embedding_model = os.getenv("RAG_EMBEDDING_MODEL", config.embedding_model)
    config.chunk_size = int(os.getenv("RAG_CHUNK_SIZE", config.chunk_size))
    config.default_top_k = int(os.getenv("RAG_DEFAULT_TOP_K", config.default_top_k))
    
    # Server configuration
    host = os.getenv("RAG_API_HOST", "0.0.0.0")
    port = int(os.getenv("RAG_API_PORT", "8000"))
    
    # Create and run server
    server = create_api_server(config, host, port)
    server.run()

if __name__ == "__main__":
    main()
