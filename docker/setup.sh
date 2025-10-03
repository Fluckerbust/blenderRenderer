#!/bin/bash

# Blender MCP Docker Setup Script
# This script sets up and starts the Blender MCP containerized environment

set -e

echo "🐳 Blender MCP Docker Setup"
echo "=========================="

# Check prerequisites
echo "📋 Checking prerequisites..."

# Check Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed or not in PATH"
    exit 1
fi

# Check Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed or not in PATH"
    exit 1
fi

echo "✅ Docker and Docker Compose are available"

# Check if Blender addon is running
echo "🔍 Checking Blender addon (port 9876)..."
if nc -z localhost 9876 2>/dev/null; then
    echo "✅ Blender addon is running on port 9876"
else
    echo "⚠️  Blender addon not detected on port 9876"
    echo "   Make sure Blender is running with the MCP addon enabled"
fi

# Check if Ollama is running
echo "🔍 Checking Ollama (port 11434)..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✅ Ollama is running on port 11434"
else
    echo "⚠️  Ollama not detected on port 11434"
    echo "   Make sure Ollama is running with: ollama serve"
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p logs

# Build and start services
echo "🏗️  Building and starting Docker services..."
docker-compose down -v --remove-orphans 2>/dev/null || true
docker-compose build --no-cache
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 10

# Check service health
echo "🏥 Checking service health..."

# Check MCP Bridge
if curl -s http://localhost:5000/health > /dev/null 2>&1; then
    echo "✅ MCP Bridge is healthy"
else
    echo "❌ MCP Bridge health check failed"
    docker-compose logs mcp-bridge
fi

# Check React Frontend
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "✅ React Frontend is healthy"
else
    echo "❌ React Frontend health check failed"
    docker-compose logs react-frontend
fi

# Display service URLs
echo ""
echo "🎉 Setup complete! Services are running:"
echo "   📱 React Frontend: http://localhost:3000"
echo "   🔌 MCP Bridge API: http://localhost:5000"
echo "   📊 Health Status: http://localhost:5000/api/health"
echo ""
echo "🔧 Useful commands:"
echo "   docker-compose logs -f          # View all logs"
echo "   docker-compose ps               # Check service status"
echo "   docker-compose down             # Stop services"
echo "   docker-compose down -v          # Stop and remove volumes"
echo ""
echo "📖 See README.md for more details"
