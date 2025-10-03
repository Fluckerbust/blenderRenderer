# Blender AI Render System

🎨 **Create 3D assets in Blender using natural language prompts powered by local AI models**

This system combines Blender with local AI (Ollama) using the Model Context Protocol (MCP) to generate 3D assets through natural language. It features a React frontend with validation preview, so you can review and approve assets before final rendering.

---

## 🚀 Quick Start

### Prerequisites
- **Windows 10/11** (PowerShell required)
- **Docker Desktop** ([Download here](https://www.docker.com/products/docker-desktop/))
- **Blender 4.5+** ([Download here](https://www.blender.org/download/))
- **Git** ([Download here](https://git-scm.com/download/win))

---

## 📦 Installation

### Step 1: Clone and Setup
```powershell
# Clone the repository
git clone <your-repo-url>
cd blenderRenderer

# Navigate to Docker directory
cd docker
```

### Step 2: Start the System
```powershell
# Start all services (this will download and build containers on first run)
docker-compose up -d

# Wait 2-3 minutes for all services to start
docker-compose ps
```

You should see 5 running containers:
- `blender-ollama` (AI Model Server)
- `blender-rag-unified` (Knowledge System) 
- `blender-mcp-bridge` (Communication Bridge)
- `blender-react-frontend` (Web Interface)
- `blender-validation` (Asset Validation)

### Step 3: Install Blender Addon
1. **Open Blender**
2. Go to **Edit → Preferences → Add-ons**
3. Click **Install** and navigate to:
   ```
   blenderRenderer/blender-open-mcp/INSTALL_THIS_ADDON.py
   ```
4. **Enable** the "Blender MCP Enhanced - Stability" addon
5. Press **N** in the 3D Viewport to open sidebar
6. Find the **"MCP Panel"** and click **"Start MCP Server"**

### Step 4: Access the Web Interface
Open your browser and go to: **http://localhost:3000**

---

## 🎯 How to Use

### Basic Workflow
1. **Open Web Interface**: Go to http://localhost:3000
2. **Enter Prompt**: Type what you want to create (e.g., "Create a detailed oak tree")
3. **Review in Validation**: Click the floating eye icon 👁️ to preview assets
4. **Approve or Regenerate**: In the validation dialog, approve or request changes
5. **Send to Blender**: Once approved, the asset is sent to Blender for final rendering

### Example Prompts
- `"Create a medieval castle with towers"`
- `"Make a low-poly car model"`
- `"Generate a forest scene with pine trees"`
- `"Create a wooden dining table"`
- `"Make a futuristic spaceship"`

### Quick Actions
Use the pre-built buttons in the web interface:
- **Create with Validation**: Tree, Airplane, Car (with preview)
- **Autonomous Actions**: Gnarled Tree, Rustic Table, Ancient Column, Forest Scene
- **Basic Objects**: Cube, Sphere, Cylinder, Camera, Light

---

## 🔧 System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   React Web    │    │    AI Models     │    │    Blender      │
│   Interface     │◄──►│    (Ollama)      │◄──►│   Application   │
│  (Port 3000)    │    │  (Port 11434)    │    │  (Port 9876)    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Validation    │    │   RAG System     │    │   MCP Bridge    │
│   Service       │    │   (Knowledge)    │    │ (Communication) │
│  (Port 9877)    │    │   (Port 8001)    │    │  (Port 5001)    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

### Core Components
- **React Frontend**: User interface with validation preview
- **MCP Bridge**: Handles communication between web interface and Blender
- **Ollama**: Local AI model server (llama3.2 or similar)
- **RAG System**: Knowledge base for 3D modeling context
- **Validation Service**: Preview and validate assets before Blender processing
- **Blender Addon**: Receives commands and creates 3D assets

---

## 🛠️ Troubleshooting

### Common Issues

#### 🔴 Containers Not Starting
```powershell
# Check Docker is running
docker --version

# Restart all services
docker-compose down
docker-compose up -d

# Check logs
docker-compose logs [service-name]
```

#### 🔴 "Timeout waiting for Blender response"
This means the validation workflow is working correctly! The system no longer calls Blender directly during validation. You should see a validation preview dialog instead.

#### 🔴 React App Not Loading
```powershell
# Check if frontend is running
docker ps | findstr react

# Restart frontend
docker-compose restart react-frontend

# Access at http://localhost:3000
```

#### 🔴 Blender Addon Not Connecting
1. Make sure MCP Server is started in Blender (sidebar → MCP Panel → Start MCP Server)
2. Check if port 9876 is available
3. Restart Blender and try again

#### 🔴 AI Model Download Issues
```powershell
# Check Ollama container
docker logs blender-ollama

# The first run downloads the AI model (may take 10-15 minutes)
# Wait for "Ollama is running" message
```

### Port Usage
- **3000**: React Web Interface
- **5001**: MCP Bridge API
- **8001**: RAG Knowledge System  
- **9876**: Blender MCP Server
- **9877**: Validation Service
- **11434**: Ollama AI Models

### Log Files
```powershell
# View logs for specific services
docker logs blender-react-frontend
docker logs blender-mcp-bridge
docker logs blender-ollama
docker logs blender-rag-unified
docker logs blender-validation
```

---

## 🔄 Development & Updates

### Updating the System
```powershell
# Pull latest changes
git pull

# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Stopping the System
```powershell
# Stop all services
docker-compose down

# Stop and remove all data
docker-compose down -v
```

### Building from Scratch
```powershell
# Clean rebuild
docker-compose down -v
docker system prune -f
docker-compose build --no-cache
docker-compose up -d
```

---

## 📋 System Requirements

### Minimum Requirements
- **RAM**: 8GB (16GB recommended)
- **Storage**: 10GB free space
- **GPU**: Any modern GPU (NVIDIA recommended for Blender rendering)
- **Internet**: Required for initial AI model download

### Recommended Setup
- **RAM**: 16GB+
- **Storage**: 20GB+ free space  
- **GPU**: NVIDIA RTX series or AMD equivalent
- **CPU**: Multi-core processor (8+ cores recommended)

---

## 📚 Advanced Usage

### Custom Prompts
The system understands detailed prompts:
```
"Create a weathered stone castle with three towers, a drawbridge, and surrounding moat. Make it medieval style with moss growing on the walls."
```

### Validation Workflow
1. Enter prompt → System creates asset data
2. Click validation eye 👁️ → Preview asset metrics
3. Check vertex count, face count, validation errors
4. Approve ✅ or request regeneration 🔄
5. Only approved assets go to Blender

### Integration with Blender
- Assets appear automatically in Blender scene
- Use standard Blender tools to modify and render
- Materials and textures are applied automatically
- Scene lighting and camera positioning included

---

## 🤝 Support

### Getting Help
1. Check this README first
2. Review container logs for errors
3. Ensure all prerequisites are installed
4. Verify Docker Desktop is running

### Performance Tips
- Close other heavy applications while running
- Ensure Docker has adequate RAM allocation (8GB+)
- Use SSD storage for better performance
- Keep Blender scene complexity reasonable for your hardware

---

## 📄 License

This project is open source. See individual component licenses in their respective directories.

---

**🎉 You're ready to create amazing 3D assets with AI! Start with simple prompts and work your way up to complex scenes.**