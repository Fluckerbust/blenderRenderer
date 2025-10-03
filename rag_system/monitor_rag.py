#!/usr/bin/env python3
"""
RAG System Status Monitor
Monitors the Blender Documentation RAG system progress and status
"""

import requests
import time
import json
import subprocess
import sys
from datetime import datetime
from typing import Dict, Any, Optional

class RAGStatusMonitor:
    """Monitor RAG system status and progress"""
    
    def __init__(self, container_name: str = "blender-rag-system", api_url: str = "http://localhost:8000"):
        self.container_name = container_name
        self.api_url = api_url
    
    def get_container_logs(self, tail: int = 50) -> str:
        """Get recent container logs"""
        try:
            result = subprocess.run([
                "docker", "logs", "--tail", str(tail), self.container_name
            ], capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                return result.stdout
            else:
                return f"Error getting logs: {result.stderr}"
        except Exception as e:
            return f"Error getting logs: {e}"
    
    def get_container_status(self) -> Dict[str, Any]:
        """Get Docker container status"""
        try:
            # Get container state
            result = subprocess.run([
                "docker", "inspect", self.container_name,
                "--format", "{{.State.Status}};{{.State.Health.Status}};{{.State.StartedAt}}"
            ], capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                status_parts = result.stdout.strip().split(';')
                return {
                    "container_status": status_parts[0] if len(status_parts) > 0 else "unknown",
                    "health_status": status_parts[1] if len(status_parts) > 1 else "unknown", 
                    "started_at": status_parts[2] if len(status_parts) > 2 else "unknown"
                }
            else:
                return {"error": f"Container not found or error: {result.stderr}"}
        except Exception as e:
            return {"error": f"Error checking container: {e}"}
    
    def check_api_status(self) -> Dict[str, Any]:
        """Check if API is responding"""
        endpoints_to_check = ["/", "/health", "/stats"]
        
        status = {
            "api_reachable": False,
            "endpoints": {},
            "error": None
        }
        
        for endpoint in endpoints_to_check:
            try:
                response = requests.get(f"{self.api_url}{endpoint}", timeout=5)
                status["endpoints"][endpoint] = {
                    "status_code": response.status_code,
                    "reachable": True,
                    "response_time": response.elapsed.total_seconds()
                }
                
                if response.status_code == 200:
                    status["api_reachable"] = True
                    if endpoint == "/health":
                        try:
                            health_data = response.json()
                            status["health_data"] = health_data
                        except:
                            pass
                    elif endpoint == "/stats":
                        try:
                            stats_data = response.json()
                            status["stats_data"] = stats_data
                        except:
                            pass
                            
            except requests.exceptions.RequestException as e:
                status["endpoints"][endpoint] = {
                    "reachable": False,
                    "error": str(e)
                }
                
        return status
    
    def parse_log_progress(self, logs: str) -> Dict[str, Any]:
        """Extract progress information from logs"""
        progress = {
            "initialization_complete": False,
            "indexing_started": False,
            "indexing_complete": False,
            "api_ready": False,
            "documents_processed": 0,
            "chunks_generated": 0,
            "current_phase": "unknown",
            "errors": [],
            "warnings": []
        }
        
        lines = logs.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Check initialization
            if "RAG system initialized" in line:
                progress["initialization_complete"] = True
                progress["current_phase"] = "initialized"
            
            # Check indexing start
            if "Starting document indexing process" in line:
                progress["indexing_started"] = True
                progress["current_phase"] = "indexing"
            
            # Check for document counts
            if "Processing" in line and "HTML files" in line:
                try:
                    # Extract number from line like "Processing 2050 HTML files"
                    parts = line.split()
                    for i, part in enumerate(parts):
                        if part.isdigit():
                            progress["documents_processed"] = int(part)
                            break
                except:
                    pass
            
            # Check for chunks
            if "chunks generated" in line.lower():
                try:
                    # Extract chunk count
                    parts = line.split()
                    for i, part in enumerate(parts):
                        if part.isdigit():
                            progress["chunks_generated"] = int(part)
                            break
                except:
                    pass
            
            # Check if indexing is complete
            if "Index building complete" in line or "initialization complete" in line:
                progress["indexing_complete"] = True
                progress["current_phase"] = "complete"
            
            # Check if API is ready
            if "Application startup complete" in line or "Started server process" in line:
                progress["api_ready"] = True
            
            # Collect errors and warnings
            if "ERROR:" in line:
                progress["errors"].append(line)
            elif "WARNING:" in line:
                progress["warnings"].append(line)
        
        return progress
    
    def get_full_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        print("🔍 Checking RAG System Status...")
        
        # Get container status
        container_status = self.get_container_status()
        print(f"📦 Container: {container_status.get('container_status', 'unknown')}")
        print(f"🏥 Health: {container_status.get('health_status', 'unknown')}")
        
        # Get logs and parse progress
        logs = self.get_container_logs(100)
        progress = self.parse_log_progress(logs)
        
        # Try API check
        api_status = self.check_api_status()
        
        # Combine everything
        full_status = {
            "timestamp": datetime.now().isoformat(),
            "container": container_status,
            "progress": progress,
            "api": api_status,
            "logs_sample": logs.split('\n')[-10:]  # Last 10 lines
        }
        
        return full_status
    
    def print_status_report(self, status: Dict[str, Any]):
        """Print a formatted status report"""
        print("\n" + "="*60)
        print("🤖 BLENDER RAG SYSTEM STATUS REPORT")
        print("="*60)
        
        # Container Status
        container = status["container"]
        print(f"\n📦 CONTAINER STATUS:")
        print(f"   Status: {container.get('container_status', 'unknown')}")
        print(f"   Health: {container.get('health_status', 'unknown')}")
        if 'started_at' in container:
            print(f"   Started: {container['started_at']}")
        
        # Progress Status  
        progress = status["progress"]
        print(f"\n⚙️  PROCESSING PROGRESS:")
        print(f"   Current Phase: {progress['current_phase']}")
        print(f"   Initialization: {'✅' if progress['initialization_complete'] else '⏳'}")
        print(f"   Indexing Started: {'✅' if progress['indexing_started'] else '⏳'}")
        print(f"   Indexing Complete: {'✅' if progress['indexing_complete'] else '⏳'}")
        print(f"   API Ready: {'✅' if progress['api_ready'] else '⏳'}")
        
        if progress['documents_processed'] > 0:
            print(f"   Documents Processed: {progress['documents_processed']}")
        
        if progress['chunks_generated'] > 0:
            print(f"   Chunks Generated: {progress['chunks_generated']}")
        
        # API Status
        api = status["api"]
        print(f"\n🌐 API STATUS:")
        print(f"   API Reachable: {'✅' if api['api_reachable'] else '❌'}")
        
        if api['api_reachable']:
            if 'health_data' in api:
                health = api['health_data']
                print(f"   Overall Health: {health.get('overall_status', 'unknown')}")
            
            if 'stats_data' in api:
                stats = api['stats_data']
                db_stats = stats.get('database_stats', {})
                print(f"   Total Chunks: {db_stats.get('total_chunks', 0)}")
                print(f"   Index Dimension: {db_stats.get('index_dimension', 0)}")
        
        # Issues
        if progress['errors']:
            print(f"\n❌ ERRORS ({len(progress['errors'])}):")
            for error in progress['errors'][-3:]:  # Show last 3 errors
                print(f"   {error}")
        
        if progress['warnings']:
            print(f"\n⚠️  WARNINGS ({len(progress['warnings'])}):")
            for warning in progress['warnings'][-3:]:  # Show last 3 warnings
                print(f"   {warning}")
        
        # Recent logs
        print(f"\n📝 RECENT LOGS:")
        for log_line in status['logs_sample']:
            if log_line.strip():
                print(f"   {log_line}")
        
        print("\n" + "="*60)
    
    def monitor_continuously(self, interval: int = 30):
        """Continuously monitor and report status"""
        print(f"🔄 Starting continuous monitoring (every {interval}s)")
        print("Press Ctrl+C to stop\n")
        
        try:
            while True:
                status = self.get_full_status()
                self.print_status_report(status)
                
                # Check if we're done
                if (status["progress"]["indexing_complete"] and 
                    status["api"]["api_reachable"]):
                    print("\n🎉 RAG SYSTEM IS READY!")
                    break
                
                print(f"\n⏰ Next check in {interval} seconds...")
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n\n👋 Monitoring stopped by user")

def main():
    """Main function"""
    monitor = RAGStatusMonitor()
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "watch":
            # Continuous monitoring
            interval = int(sys.argv[2]) if len(sys.argv) > 2 else 30
            monitor.monitor_continuously(interval)
        elif sys.argv[1] == "logs":
            # Show recent logs
            logs = monitor.get_container_logs(50)
            print("📝 RECENT CONTAINER LOGS:")
            print("="*50)
            print(logs)
        else:
            print("Usage: python monitor_rag.py [watch [interval]|logs]")
    else:
        # Single status check
        status = monitor.get_full_status()
        monitor.print_status_report(status)

if __name__ == "__main__":
    main()
