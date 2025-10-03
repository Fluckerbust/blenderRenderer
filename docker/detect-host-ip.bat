@echo off
REM Helper script to detect and configure the correct host IP for Docker networking on Windows

echo 🔍 Detecting network configuration for Docker on Windows...

REM On Windows with Docker Desktop, host.docker.internal should work
set HOST_IP=host.docker.internal
echo 📺 Windows detected - using host.docker.internal

REM Update .env file
echo 📝 Updating .env file with host IP: %HOST_IP%
powershell -Command "(Get-Content .env) -replace 'BLENDER_HOST=.*', 'BLENDER_HOST=%HOST_IP%' | Set-Content .env"
powershell -Command "(Get-Content .env) -replace 'OLLAMA_URL=.*', 'OLLAMA_URL=http://%HOST_IP%:11434' | Set-Content .env"

echo ✅ Network configuration updated!
echo    Blender addon should be accessible at: %HOST_IP%:9876
echo    Ollama should be accessible at: %HOST_IP%:11434

REM Test connectivity
echo 🔍 Testing connectivity...

REM Test Blender addon
powershell -Command "Test-NetConnection -ComputerName %HOST_IP% -Port 9876 -InformationLevel Quiet" >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Blender addon is reachable at %HOST_IP%:9876
) else (
    echo ❌ Cannot reach Blender addon at %HOST_IP%:9876
    echo    Make sure Blender is running with the MCP addon enabled
)

REM Test Ollama
curl -s http://%HOST_IP%:11434/api/tags >nul 2>&1
if %errorlevel% equ 0 (
    echo ✅ Ollama is reachable at %HOST_IP%:11434
) else (
    echo ❌ Cannot reach Ollama at %HOST_IP%:11434
    echo    Make sure Ollama is running with: ollama serve
)

echo.
echo 💡 If connectivity tests fail, you might need to:
echo    1. Check Windows Firewall settings
echo    2. Ensure Docker Desktop is using WSL2 backend
echo    3. Verify Blender and Ollama are bound to 0.0.0.0 not 127.0.0.1
