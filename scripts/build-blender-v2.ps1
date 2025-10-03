# Build Script for Blender Render Pod v2
# =====================================

param(
    [string]$Action = "build",
    [switch]$NoBuild,
    [switch]$Force
)

Write-Host "🐳 Blender Render Pod v2 Builder" -ForegroundColor Cyan
Write-Host "=================================" -ForegroundColor Cyan

$ProjectRoot = Split-Path -Parent $PSScriptRoot
$DockerDir = Join-Path $ProjectRoot "blender-agent-pipeline\docker"

function Show-Header {
    param([string]$Title)
    Write-Host ""
    Write-Host "🔹 $Title" -ForegroundColor Yellow
    Write-Host ("-" * ($Title.Length + 4)) -ForegroundColor DarkGray
}

function Test-DockerAvailable {
    try {
        $dockerVersion = docker --version 2>$null
        if ($dockerVersion) {
            Write-Host "✅ Docker: $dockerVersion" -ForegroundColor Green
            return $true
        }
    } catch {
        Write-Host "❌ Docker not available" -ForegroundColor Red
        return $false
    }
}

function Build-BlenderImageV2 {
    Show-Header "Building Blender Render Pod v2"
    
    Write-Host "📦 Building image: blender-render:v2" -ForegroundColor Yellow
    Write-Host "   Context: $ProjectRoot" -ForegroundColor Cyan
    Write-Host "   Dockerfile: $DockerDir\Dockerfile.blender.v2" -ForegroundColor Cyan
    
    $buildCmd = @(
        "docker", "build",
        "-f", "$DockerDir\Dockerfile.blender.v2",
        "-t", "blender-render:v2",
        "--label", "version=v2",
        "--label", "description=Blender Render Pod v2 with validation and preview",
        "$ProjectRoot"
    )
    
    if ($Force) {
        $buildCmd += "--no-cache"
        Write-Host "   Force rebuild: enabled" -ForegroundColor Yellow
    }
    
    Write-Host "   Command: $($buildCmd -join ' ')" -ForegroundColor DarkGray
    Write-Host ""
    
    try {
        $process = Start-Process -FilePath "docker" -ArgumentList ($buildCmd[1..($buildCmd.Length-1)]) -Wait -PassThru -NoNewWindow
        
        if ($process.ExitCode -eq 0) {
            Write-Host "✅ Successfully built blender-render:v2" -ForegroundColor Green
            return $true
        } else {
            Write-Host "❌ Build failed with exit code: $($process.ExitCode)" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host "❌ Build error: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

function Start-BlenderServicesV2 {
    Show-Header "Starting Blender Services v2"
    
    $composeFile = Join-Path $DockerDir "docker-compose.v2.yml"
    
    if (!(Test-Path $composeFile)) {
        Write-Host "❌ docker-compose.v2.yml not found" -ForegroundColor Red
        return $false
    }
    
    Write-Host "🚀 Starting services with docker-compose..." -ForegroundColor Yellow
    Write-Host "   Compose file: $composeFile" -ForegroundColor Cyan
    
    try {
        Set-Location $DockerDir
        
        # Start services
        docker-compose -f docker-compose.v2.yml up -d
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ Services started successfully" -ForegroundColor Green
            
            # Wait for services to be ready
            Write-Host "⏳ Waiting for services to be ready..." -ForegroundColor Yellow
            Start-Sleep -Seconds 10
            
            # Check service health
            Show-ServiceStatus
            return $true
        } else {
            Write-Host "❌ Failed to start services" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host "❌ Service start error: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    } finally {
        Set-Location $ProjectRoot
    }
}

function Show-ServiceStatus {
    Show-Header "Service Status"
    
    try {
        $services = @(
            @{ Name = "Blender v2"; Port = 9876; Description = "Blender socket server" },
            @{ Name = "Validation"; Port = 9877; Description = "Asset validation API" },
            @{ Name = "Preview"; Port = 9878; Description = "Preview generation server" },
            @{ Name = "Ollama"; Port = 11434; Description = "LLM inference server" }
        )
        
        foreach ($service in $services) {
            try {
                $connection = Test-NetConnection -ComputerName localhost -Port $service.Port -WarningAction SilentlyContinue
                if ($connection.TcpTestSucceeded) {
                    Write-Host "✅ $($service.Name) (port $($service.Port)): Online" -ForegroundColor Green
                } else {
                    Write-Host "❌ $($service.Name) (port $($service.Port)): Offline" -ForegroundColor Red
                }
            } catch {
                Write-Host "❌ $($service.Name) (port $($service.Port)): Error checking" -ForegroundColor Red
            }
        }
        
        # Show docker container status
        Write-Host ""
        Write-Host "📋 Container Status:" -ForegroundColor Cyan
        docker ps --filter "name=blender" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
        
    } catch {
        Write-Host "⚠️ Could not check service status" -ForegroundColor Yellow
    }
}

function Stop-BlenderServicesV2 {
    Show-Header "Stopping Blender Services v2"
    
    $composeFile = Join-Path $DockerDir "docker-compose.v2.yml"
    
    try {
        Set-Location $DockerDir
        docker-compose -f docker-compose.v2.yml down
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ Services stopped successfully" -ForegroundColor Green
        } else {
            Write-Host "❌ Failed to stop services" -ForegroundColor Red
        }
    } catch {
        Write-Host "❌ Service stop error: $($_.Exception.Message)" -ForegroundColor Red
    } finally {
        Set-Location $ProjectRoot
    }
}

function Show-ImageInfo {
    Show-Header "Blender v2 Image Information"
    
    try {
        $imageInfo = docker images blender-render:v2 --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}"
        if ($imageInfo) {
            Write-Host $imageInfo
            
            # Show detailed info
            Write-Host ""
            docker inspect blender-render:v2 --format "{{json .Config.Labels}}" | ConvertFrom-Json | Format-Table -AutoSize
        } else {
            Write-Host "❌ blender-render:v2 image not found" -ForegroundColor Red
        }
    } catch {
        Write-Host "⚠️ Could not get image information" -ForegroundColor Yellow
    }
}

function Test-ValidationAPI {
    Show-Header "Testing Validation API"
    
    try {
        # Test validation server
        Write-Host "🔍 Testing validation server..." -ForegroundColor Yellow
        $response = Invoke-RestMethod -Uri "http://localhost:9877/health" -TimeoutSec 5
        
        if ($response.status -eq "healthy") {
            Write-Host "✅ Validation server is healthy" -ForegroundColor Green
            Write-Host "   Service: $($response.service)" -ForegroundColor Cyan
            Write-Host "   Mesh processing: $($response.mesh_processing)" -ForegroundColor Cyan
        }
        
        # Test preview server
        Write-Host "🎨 Testing preview server..." -ForegroundColor Yellow
        $response = Invoke-RestMethod -Uri "http://localhost:9878/health" -TimeoutSec 5
        
        if ($response.status -eq "healthy") {
            Write-Host "✅ Preview server is healthy" -ForegroundColor Green
            Write-Host "   Service: $($response.service)" -ForegroundColor Cyan
        }
        
    } catch {
        Write-Host "❌ API test failed: $($_.Exception.Message)" -ForegroundColor Red
    }
}

# Main script logic
switch ($Action.ToLower()) {
    "build" {
        if (!(Test-DockerAvailable)) {
            Write-Host "❌ Docker is required for building" -ForegroundColor Red
            exit 1
        }
        
        $success = Build-BlenderImageV2
        if ($success) {
            Show-ImageInfo
            
            if (!$NoBuild) {
                Write-Host ""
                Write-Host "💡 Next steps:" -ForegroundColor Cyan
                Write-Host "   1. Start services: .\build-blender-v2.ps1 start" -ForegroundColor Gray
                Write-Host "   2. Test validation: .\build-blender-v2.ps1 test" -ForegroundColor Gray
                Write-Host "   3. Check status: .\build-blender-v2.ps1 status" -ForegroundColor Gray
            }
        } else {
            exit 1
        }
    }
    
    "start" {
        Start-BlenderServicesV2
    }
    
    "stop" {
        Stop-BlenderServicesV2
    }
    
    "restart" {
        Stop-BlenderServicesV2
        Start-Sleep -Seconds 3
        Start-BlenderServicesV2
    }
    
    "status" {
        Show-ServiceStatus
    }
    
    "info" {
        Show-ImageInfo
    }
    
    "test" {
        Test-ValidationAPI
    }
    
    "logs" {
        Show-Header "Container Logs"
        $composeFile = Join-Path $DockerDir "docker-compose.v2.yml"
        Set-Location $DockerDir
        docker-compose -f docker-compose.v2.yml logs --tail=50
        Set-Location $ProjectRoot
    }
    
    "clean" {
        Show-Header "Cleaning v2 Resources"
        
        # Stop services
        Stop-BlenderServicesV2
        
        # Remove image
        Write-Host "🗑️ Removing v2 image..." -ForegroundColor Yellow
        docker rmi blender-render:v2 -f
        
        # Clean volumes
        Write-Host "🗑️ Cleaning v2 volumes..." -ForegroundColor Yellow
        docker volume prune -f --filter label=com.docker.compose.project=blender-agent-pipeline
        
        Write-Host "✅ Cleanup complete" -ForegroundColor Green
    }
    
    default {
        Write-Host ""
        Write-Host "🐳 Blender Render Pod v2 Builder" -ForegroundColor Cyan
        Write-Host ""
        Write-Host "Available commands:" -ForegroundColor White
        Write-Host "  build       - Build the v2 Docker image" -ForegroundColor Green
        Write-Host "  start       - Start v2 services" -ForegroundColor Green
        Write-Host "  stop        - Stop v2 services" -ForegroundColor Green
        Write-Host "  restart     - Restart v2 services" -ForegroundColor Green
        Write-Host "  status      - Show service status" -ForegroundColor Green
        Write-Host "  info        - Show image information" -ForegroundColor Green
        Write-Host "  test        - Test validation APIs" -ForegroundColor Green
        Write-Host "  logs        - Show container logs" -ForegroundColor Green
        Write-Host "  clean       - Remove v2 image and volumes" -ForegroundColor Green
        Write-Host ""
        Write-Host "Options:" -ForegroundColor Yellow
        Write-Host "  -Force      - Force rebuild (no cache)" -ForegroundColor Gray
        Write-Host "  -NoBuild    - Skip post-build messages" -ForegroundColor Gray
        Write-Host ""
        Write-Host "Examples:" -ForegroundColor Yellow
        Write-Host "  .\build-blender-v2.ps1 build" -ForegroundColor Gray
        Write-Host "  .\build-blender-v2.ps1 build -Force" -ForegroundColor Gray
        Write-Host "  .\build-blender-v2.ps1 start" -ForegroundColor Gray
        Write-Host "  .\build-blender-v2.ps1 test" -ForegroundColor Gray
    }
}

Write-Host ""
Write-Host "🐳 Blender v2 Builder Complete" -ForegroundColor Cyan