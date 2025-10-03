@echo off
REM Blender MCP Docker Setup Script for Windows
REM This script sets up and starts the Blender MCP containerized environment

echo 🐳 Blender MCP Docker Setup
echo ==========================

REM First run network detection
echo 🔍 Detecting network configuration...
call detect-host-ip.bat

echo.
REM Check prerequisites
echo 📋 Checking prerequisites...

REM Check Docker
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker is not installed or not in PATH
    exit /b 1
)

REM Check Docker Compose
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose is not installed or not in PATH
    exit /b 1
)

echo ✅ Docker and Docker Compose are available

REM Check if Blender addon is running
echo 🔍 Checking Blender addon (port 9876)...
powershell -Command "Test-NetConnection -ComputerName localhost -Port 9876 -InformationLevel Quiet" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Blender addon is running on port 9876
) else (
    echo ⚠️  Blender addon not detected on port 9876
    echo    Make sure Blender is running with the MCP addon enabled
)

REM Check if Ollama is running
echo 🔍 Checking Ollama (port 11434)...
curl -s http://localhost:11434/api/tags >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Ollama is running on port 11434
) else (
    echo ⚠️  Ollama not detected on port 11434
    echo    Make sure Ollama is running with: ollama serve
)

REM Create necessary directories
echo 📁 Creating directories...
if not exist logs mkdir logs

REM Build and start services
echo 🏗️  Building and starting Docker services...
docker-compose down -v --remove-orphans >nul 2>&1
docker-compose build --no-cache
docker-compose up -d

REM Wait for services to be ready
echo ⏳ Waiting for services to start...
timeout /t 10 /nobreak >nul

REM Check service health
echo 🏥 Checking service health...

REM Check MCP Bridge
curl -s http://localhost:5000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ MCP Bridge is healthy
) else (
    echo ❌ MCP Bridge health check failed
    docker-compose logs mcp-bridge
)

REM Check React Frontend
curl -s http://localhost:3000 >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ React Frontend is healthy
) else (
    echo ❌ React Frontend health check failed
    docker-compose logs react-frontend
)

REM Display service URLs
echo.
echo 🎉 Setup complete! Services are running:
echo    📱 React Frontend: http://localhost:3000
echo    🔌 MCP Bridge API: http://localhost:5000
echo    📊 Health Status: http://localhost:5000/api/health
echo.
echo 🔧 Useful commands:
echo    docker-compose logs -f          # View all logs
echo    docker-compose ps               # Check service status
echo    docker-compose down             # Stop services
echo    docker-compose down -v          # Stop and remove volumes
echo.
echo 📖 See README.md for more details

pause
