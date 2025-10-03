#!/usr/bin/env python3
"""
Simple RAG status checker and lightweight test
"""

import os
import sys
import time
import requests
from pathlib import Path

def check_docker_container():
    """Check if the Docker container is running"""
    import subprocess
    
    try:
        result = subprocess.run(
            ["docker", "ps", "--filter", "name=blender-rag-system", "--format", "{{.Status}}"],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
        else:
            return "Not running"
    except Exception as e:
        return f"Error: {e}"

def check_api_health():
    """Check if the API is responding"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            return response.json()
        else:
            return f"HTTP {response.status_code}"
    except requests.exceptions.ConnectionError:
        return "Connection refused - API not ready"
    except requests.exceptions.Timeout:
        return "Timeout - API slow to respond"
    except Exception as e:
        return f"Error: {e}"

def check_documentation_folders():
    """Check if documentation folders exist"""
    api_docs = Path("../blender_python_reference_4_5")
    manual_docs = Path("../blender_manual_v450_en.html")
    
    api_exists = api_docs.exists()
    manual_exists = manual_docs.exists()
    
    api_count = 0
    manual_count = 0
    
    if api_exists:
        try:
            api_count = len(list(api_docs.rglob("*.html")))
        except:
            api_count = "Error counting"
    
    if manual_exists:
        try:
            if manual_docs.is_file():
                manual_count = 1
            else:
                manual_count = len(list(manual_docs.rglob("*.html")))
        except:
            manual_count = "Error counting"
    
    return {
        "api_docs_exist": api_exists,
        "manual_docs_exist": manual_exists,
        "api_file_count": api_count,
        "manual_file_count": manual_count
    }

def test_local_dependencies():
    """Test if required dependencies are available locally"""
    results = {}
    
    # Test sentence-transformers
    try:
        import sentence_transformers
        results["sentence_transformers"] = "✅ Available"
    except ImportError:
        results["sentence_transformers"] = "❌ Missing"
    
    # Test faiss
    try:
        import faiss
        results["faiss"] = "✅ Available"
    except ImportError:
        results["faiss"] = "❌ Missing"
    
    # Test other deps
    deps = ["beautifulsoup4", "tiktoken", "transformers", "torch", "fastapi"]
    for dep in deps:
        try:
            __import__(dep.replace("-", "_"))
            results[dep] = "✅ Available"
        except ImportError:
            results[dep] = "❌ Missing"
    
    return results

def main():
    """Main status check"""
    
    print("🔍 BLENDER RAG SYSTEM STATUS CHECK")
    print("=" * 50)
    
    # Check Docker container
    print("\n📦 Docker Container Status:")
    container_status = check_docker_container()
    print(f"   Status: {container_status}")
    
    # Check API health
    print("\n🌐 API Health Check:")
    api_status = check_api_health()
    print(f"   Health: {api_status}")
    
    # Check documentation folders
    print("\n📚 Documentation Folders:")
    docs_status = check_documentation_folders()
    for key, value in docs_status.items():
        print(f"   {key}: {value}")
    
    # Check local dependencies
    print("\n🔧 Local Dependencies:")
    deps_status = test_local_dependencies()
    for dep, status in deps_status.items():
        print(f"   {dep}: {status}")
    
    # Recommendations
    print("\n💡 Recommendations:")
    
    if "Not running" in container_status:
        print("   • Container is not running - needs restart")
    
    if "Connection refused" in str(api_status):
        print("   • API not responding - container may be starting or crashed")
    
    missing_deps = [dep for dep, status in deps_status.items() if "❌" in status]
    if missing_deps:
        print(f"   • Missing dependencies: {', '.join(missing_deps)}")
        print("   • Run: pip install sentence-transformers faiss-cpu")
    
    if docs_status["api_file_count"] > 1000:
        print("   • Large dataset detected - consider processing in chunks")
    
    # Simple restart command
    print("\n🚀 Quick Actions:")
    print("   • Restart container: docker-compose restart")
    print("   • View logs: docker logs -f blender-rag-system")
    print("   • Test locally: python test_rag.py")

if __name__ == "__main__":
    main()
