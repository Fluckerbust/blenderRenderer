# Blender Documentation RAG System

A comprehensive Retrieval-Augmented Generation (RAG) system for Blender Python API and User Manual documentation. This system enables autonomous agents to access and retrieve relevant documentation to enhance their responses and capabilities.

## Features

- **Semantic Document Processing**: Intelligent chunking of HTML/Markdown documentation with preservation of code blocks and structure
- **Multi-Model Embeddings**: Support for multiple embedding models including sentence-transformers, OpenAI, and fallback options
- **Vector Database**: FAISS-based vector search with SQLite metadata storage
- **Agent Integration**: Specialized query interface designed for autonomous agents
- **REST API**: Full HTTP API for external integration
- **Docker Support**: Complete containerization for easy deployment
- **Comprehensive Monitoring**: Health checks, statistics, and performance monitoring

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Documentation  │────│  Document        │────│  Semantic       │
│  (HTML/MD)      │    │  Processor       │    │  Chunks         │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Vector DB      │◄───│  Embedding       │◄───│  Chunk          │
│  (FAISS)        │    │  System          │    │  Processing     │
└─────────────────┘    └──────────────────┘    └─────────────────┘
        │
        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Search         │────│  RAG System      │────│  Agent          │
│  Interface      │    │  Orchestrator    │    │  Integration    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
        │
        ▼
┌─────────────────┐
│  REST API       │
│  (FastAPI)      │
└─────────────────┘
```

## Quick Start

### 1. Prerequisites

- Python 3.11+
- Blender documentation folders:
  - `blender_python_reference_4_5/` (Python API docs)
  - `blender_manual_v450_en.html/` (User Manual)

### 2. Installation

```bash
# Clone or download the RAG system
cd rag_system

# Install dependencies
pip install -r requirements.txt

# Quick test
python test_rag.py
```

### 3. Docker Deployment (Recommended)

```bash
# Ensure documentation folders are in ./docs/
mkdir -p docs
# Copy your Blender documentation to:
# - docs/blender_python_reference_4_5/
# - docs/blender_manual_v450_en.html/

# Start with Docker Compose
docker-compose up -d

# Check health
curl http://localhost:8000/health
```

## Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `RAG_API_HOST` | `0.0.0.0` | API server host |
| `RAG_API_PORT` | `8000` | API server port |
| `RAG_API_DOCS_PATH` | `blender_python_reference_4_5` | Python API docs path |
| `RAG_MANUAL_DOCS_PATH` | `blender_manual_v450_en.html` | User manual path |
| `RAG_DB_PATH` | `rag_database` | Vector database storage path |
| `RAG_EMBEDDING_MODEL` | `minilm` | Embedding model (`minilm`, `codebert`, `openai`) |
| `RAG_CHUNK_SIZE` | `768` | Document chunk size in tokens |
| `RAG_DEFAULT_TOP_K` | `10` | Default number of results |
| `RAG_SCORE_THRESHOLD` | `0.3` | Minimum similarity score |
| `OPENAI_API_KEY` | - | OpenAI API key (if using OpenAI embeddings) |

## API Usage

### Basic Query

```python
import requests

response = requests.post("http://localhost:8000/query", json={
    "query": "How to create a cube in Blender using Python?",
    "top_k": 5,
    "score_threshold": 0.3
})

results = response.json()
print(f"Found {results['total_results']} results")
for doc in results['retrieved']:
    print(f"- {doc['section']}: {doc['content'][:100]}...")
```

### Agent Integration

```python
import requests

response = requests.post("http://localhost:8000/agent/query", json={
    "query": "Create a material with procedural textures",
    "context": {
        "agent_capabilities": ["MATERIAL_CREATION"],
        "task_type": "shading",
        "prefer_api": True
    },
    "agent_id": "material_agent_001"
})

agent_data = response.json()
documentation = agent_data['documentation']
```

## Agent Integration

The RAG system is designed to seamlessly integrate with autonomous agents. Here's how to connect it with your agent system:

### 1. Direct Integration

```python
from rag_system import create_rag_system, create_default_config

# Initialize RAG system
config = create_default_config(
    api_docs_path="path/to/api/docs",
    manual_docs_path="path/to/manual/docs", 
    db_path="rag_database"
)

rag_system = create_rag_system(config)
rag_system.initialize()

# In your agent code
def enhanced_agent_query(user_prompt, agent_context):
    # Query RAG system for relevant documentation
    rag_response = rag_system.query_for_agent(
        agent_query=user_prompt,
        context=agent_context
    )
    
    # Combine user prompt with documentation
    enhanced_prompt = f"""
    User Request: {user_prompt}
    
    Relevant Documentation:
    {format_documentation(rag_response['documentation'])}
    
    Please provide a comprehensive response using the above documentation.
    """
    
    return enhanced_prompt
```

### 2. HTTP API Integration

```python
import requests

class RAGEnhancedAgent:
    def __init__(self, rag_api_url="http://localhost:8000"):
        self.rag_api_url = rag_api_url
    
    def get_documentation_context(self, query, capabilities):
        response = requests.post(f"{self.rag_api_url}/agent/query", json={
            "query": query,
            "context": {
                "agent_capabilities": capabilities,
                "prefer_api": True
            }
        })
        
        return response.json()['documentation']
    
    def process_request(self, user_request, agent_capabilities):
        # Get relevant documentation
        docs = self.get_documentation_context(user_request, agent_capabilities)
        
        # Enhance the prompt with documentation
        enhanced_request = self.format_enhanced_request(user_request, docs)
        
        # Process with your agent logic
        return self.execute_agent_logic(enhanced_request)
```

## System Components

### Document Processor (`document_processor.py`)
- Parses HTML and Markdown documentation
- Semantic chunking with token counting
- Metadata extraction for API functions, operators, and classes
- Preserves code blocks and section structure

### Embedding System (`embedding_system.py`)
- Multi-model support with automatic fallbacks
- Batch processing for efficiency
- Caching for improved performance
- Support for sentence-transformers, OpenAI, and TF-IDF

### Vector Database (`vector_database.py`)
- FAISS-based vector indexing
- SQLite metadata storage
- Advanced search with filtering
- Query caching and performance optimization

### Main RAG System (`rag_system.py`)
- Orchestrates all components
- Agent-specific query processing
- Performance monitoring and statistics
- Thread-safe operations

### API Server (`api_server.py`)
- FastAPI-based REST interface
- Comprehensive endpoint coverage
- Health monitoring and metrics
- Background index rebuilding

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Service information |
| `/query` | POST | Standard documentation query |
| `/agent/query` | POST | Agent-optimized query |
| `/health` | GET | System health check |
| `/stats` | GET | Performance statistics |
| `/admin/rebuild` | POST | Rebuild documentation index |
| `/admin/clear-cache` | POST | Clear system caches |

## Performance Optimization

### Memory Usage
- Lazy loading of embedding models
- Chunked processing for large documents
- Configurable batch sizes
- Memory-mapped FAISS indices

### Speed Optimization
- Vector search caching
- Pre-computed embeddings
- Parallel processing
- Index optimization

### Scalability
- Horizontal scaling with multiple instances
- Load balancing support
- Persistent storage
- Health monitoring

## Troubleshooting

### Common Issues

1. **Index not building**
   - Check documentation paths exist
   - Verify write permissions to database directory
   - Check available disk space and memory

2. **Poor search results**
   - Adjust `score_threshold` (lower = more results)
   - Try different embedding models
   - Check chunk size settings

3. **Memory issues**
   - Reduce `batch_size`
   - Use CPU-only models
   - Increase system memory

4. **Slow performance**
   - Enable caching
   - Use SSD storage for database
   - Optimize chunk size

### Debug Mode

```bash
# Enable debug logging
export PYTHONPATH=/app/rag_system
export LOG_LEVEL=DEBUG
python test_rag.py
```

### Health Monitoring

```bash
# Check system health
curl http://localhost:8000/health

# Get detailed statistics
curl http://localhost:8000/stats
```

## Development

### Running Tests

```bash
# Basic functionality test
python test_rag.py

# API server test
python -c "from api_server import main; main()" &
curl http://localhost:8000/health
```

### Adding New Features

1. **Custom Embedding Models**: Extend `embedding_system.py`
2. **New Document Types**: Modify `document_processor.py`
3. **Additional Endpoints**: Update `api_server.py`
4. **Enhanced Filters**: Extend search functionality in `vector_database.py`

## Production Deployment

### Docker Production Setup

```bash
# Production deployment
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# With monitoring
docker-compose --profile monitoring up -d

# With reverse proxy
docker-compose --profile proxy up -d
```

### Kubernetes Deployment

```yaml
# Example Kubernetes deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: blender-rag
spec:
  replicas: 2
  selector:
    matchLabels:
      app: blender-rag
  template:
    metadata:
      labels:
        app: blender-rag
    spec:
      containers:
      - name: rag-system
        image: blender-rag:latest
        ports:
        - containerPort: 8000
        env:
        - name: RAG_DB_PATH
          value: "/data"
        volumeMounts:
        - name: data-volume
          mountPath: /data
        - name: docs-volume
          mountPath: /app/docs
      volumes:
      - name: data-volume
        persistentVolumeClaim:
          claimName: rag-data-pvc
      - name: docs-volume
        configMap:
          name: blender-docs
```

## License

This RAG system is designed to work with Blender documentation and should comply with Blender's documentation licensing terms.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review logs in `/app/logs/`
3. Use the health check endpoint
4. Check system statistics

## Contributing

Contributions are welcome! Please:
1. Follow the existing code structure
2. Add tests for new features
3. Update documentation
4. Maintain backward compatibility
