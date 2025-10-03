# Blender MCP Docker Setup

This Docker configuration provides a complete containerized setup for the Blender MCP server and React frontend.

## Architecture

- **mcp-bridge**: Python service with HTTP bridge for MCP server + Ollama integration
- **react-frontend**: React app served by nginx with proxy to MCP bridge
- **health-check**: Verifies external dependencies (Blender addon, Ollama)

## Prerequisites

1. **Blender** with the MCP addon running on port 9876
2. **Ollama** running on port 11434 with llama3:latest model
3. **Docker** and **Docker Compose** installed

⚠️ **Important**: Make sure Blender and Ollama are bound to `0.0.0.0` (all interfaces) not just `127.0.0.1` (localhost) so Docker containers can access them.

## Network Configuration

Docker containers can't access `localhost` on the host machine. The setup uses:
- **Windows/Mac**: `host.docker.internal` (Docker Desktop feature)
- **Linux**: Auto-detected host gateway IP

Run the network detection script first:
```bash
# Windows
./detect-host-ip.bat

# Linux/Mac
./detect-host-ip.sh
```

## Quick Start

```bash
# Navigate to docker directory
cd docker

# Start all services
docker-compose up --build

# Or run in background
docker-compose up --build -d
```

## Service URLs

- **React Frontend**: http://localhost:3000
- **MCP Bridge API**: http://localhost:5000
- **Health Check**: http://localhost:5000/api/health

## Environment Variables

You can customize the configuration by setting these environment variables:

```bash
# In docker-compose.yml or .env file
BLENDER_HOST=host.docker.internal  # Where Blender addon is running
BLENDER_PORT=9876                  # Blender addon port
OLLAMA_URL=http://host.docker.internal:11434  # Ollama service URL
```

## Docker Commands

```bash
# Build only
docker-compose build

# Start services
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Remove volumes and networks
docker-compose down -v --remove-orphans

# Rebuild from scratch
docker-compose down -v
docker-compose build --no-cache
docker-compose up
```

## Development

For development with live reloading:

```bash
# Start only the MCP bridge
docker-compose up mcp-bridge

# Run React dev server locally
cd ../blender-mcp-react
npm run dev
```

## Troubleshooting

1. **Blender connection issues**: Ensure Blender addon is running on port 9876
2. **Ollama connection issues**: Verify Ollama is accessible at localhost:11434
3. **Docker network issues**: Try `docker-compose down -v` and rebuild
4. **Permission issues**: Check Docker Desktop settings for file sharing

## Health Checks

All services include health checks:
- MCP Bridge: Checks API responsiveness
- React Frontend: Checks nginx server
- External dependencies: Verifies Blender and Ollama connectivity

View health status:
```bash
docker-compose ps
```

## Scaling

To run multiple instances:
```bash
docker-compose up --scale mcp-bridge=2
```

## Production Deployment

For production, consider:
1. Using environment-specific config files
2. Setting up proper logging and monitoring
3. Using secrets management for sensitive data
4. Setting up reverse proxy (nginx/traefik) for SSL termination
