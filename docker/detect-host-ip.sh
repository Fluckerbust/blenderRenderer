#!/bin/bash
# Helper script to detect and configure the correct host IP for Docker networking

echo "🔍 Detecting network configuration for Docker..."

# Check if we're on Windows/Mac (Docker Desktop) or Linux
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" || "$OSTYPE" == "win32" ]]; then
    echo "📺 Windows detected - using host.docker.internal"
    HOST_IP="host.docker.internal"
elif [[ "$OSTYPE" == "darwin"* ]]; then
    echo "🍎 macOS detected - using host.docker.internal"
    HOST_IP="host.docker.internal"
else
    echo "🐧 Linux detected - finding host gateway IP"
    # For Linux, we need to find the host IP
    HOST_IP=$(ip route show default | awk '/default/ {print $3}' | head -n1)
    if [[ -z "$HOST_IP" ]]; then
        # Alternative method
        HOST_IP=$(docker network inspect bridge | grep "Gateway" | awk '{print $2}' | tr -d '",' | head -n1)
    fi
    if [[ -z "$HOST_IP" ]]; then
        echo "⚠️  Could not detect host IP automatically"
        echo "   Please manually set BLENDER_HOST and OLLAMA_URL in .env file"
        echo "   You can find your host IP with: ip addr show docker0"
        exit 1
    fi
    echo "🌐 Host IP detected: $HOST_IP"
fi

# Update .env file
echo "📝 Updating .env file with host IP: $HOST_IP"
sed -i.bak "s/BLENDER_HOST=.*/BLENDER_HOST=$HOST_IP/" .env
sed -i.bak "s|OLLAMA_URL=.*|OLLAMA_URL=http://$HOST_IP:11434|" .env

echo "✅ Network configuration updated!"
echo "   Blender addon should be accessible at: $HOST_IP:9876"
echo "   Ollama should be accessible at: $HOST_IP:11434"

# Test connectivity
echo "🔍 Testing connectivity..."

if nc -z $HOST_IP 9876 2>/dev/null; then
    echo "✅ Blender addon is reachable at $HOST_IP:9876"
else
    echo "❌ Cannot reach Blender addon at $HOST_IP:9876"
    echo "   Make sure Blender is running with the MCP addon enabled"
fi

if curl -s http://$HOST_IP:11434/api/tags >/dev/null 2>&1; then
    echo "✅ Ollama is reachable at $HOST_IP:11434"
else
    echo "❌ Cannot reach Ollama at $HOST_IP:11434"
    echo "   Make sure Ollama is running with: ollama serve"
fi
