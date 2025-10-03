#!/usr/bin/env python3
"""
HTTP Bridge for Blender MCP Server - Dockerized Version with Autonomous Asset Generation
Provides REST API endpoints for the React frontend
"""
import os
import asyncio
import sys
import json
import time
from flask import Flask, request, jsonify
from flask_cors import CORS
import httpx
import socket
import logging

# Import enhanced safe asset system with RAG fallback
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
try:
    from enhanced_safe_asset_bridge import EnhancedSafeAssetBridge as AutonomousAssetMCPBridge
    AUTONOMOUS_ENABLED = True
    print("🛡️ Enhanced Safe Asset System with RAG fallback enabled")
except ImportError as e:
    print(f"⚠️ Enhanced Safe Asset System not available: {e}")
    try:
        # Fallback to RAG system only
        from rag_autonomous_asset_integration import RAGEnhancedMCPBridge as AutonomousAssetMCPBridge
        AUTONOMOUS_ENABLED = True
        print("🤖 RAG-Enhanced Autonomous Asset Generation enabled")
    except ImportError as e:
        print(f"⚠️ RAG-Enhanced Autonomous Asset Generation not available: {e}")
        try:
            # Fallback to original autonomous system
            from autonomous_asset_integration import AutonomousAssetMCPBridge
            AUTONOMOUS_ENABLED = True
            print("🤖 Fallback: Original Autonomous Asset Generation enabled")
        except ImportError as e2:
            print(f"⚠️ No autonomous systems available: {e2}")
            AUTONOMOUS_ENABLED = False

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Global autonomous bridge
autonomous_bridge = None

def get_autonomous_bridge():
    global autonomous_bridge
    if autonomous_bridge is None and AUTONOMOUS_ENABLED:
        autonomous_bridge = AutonomousAssetMCPBridge()
    return autonomous_bridge

# Configuration from environment variables
BLENDER_HOST = os.getenv('BLENDER_HOST', 'host.docker.internal')
BLENDER_PORT = int(os.getenv('BLENDER_PORT', '9876'))
OLLAMA_URL = os.getenv('OLLAMA_URL', 'http://host.docker.internal:11434')

# Fallback URLs for Ollama (prioritizing container networking)
OLLAMA_FALLBACK_URLS = [
    'http://blender-ollama:11434',  # Primary: container name
    'http://host.docker.internal:11434',  # Fallback: host service
    'http://localhost:11434',
    'http://127.0.0.1:11434',
    'http://172.17.0.1:11434',  # Docker default bridge
    'http://192.168.65.2:11434'  # Docker Desktop VM IP
]

class BlenderConnection:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.sock = None
        self.timeout = 15.0
        self.last_health_check = 0
        self.health_cache_duration = 10  # Cache health status for 10 seconds
        self.cached_health = None

    def connect(self) -> bool:
        try:
            if self.sock:
                self.disconnect()
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            self.sock.settimeout(self.timeout)
            logger.info(f"Connected to Blender at {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to Blender: {e}")
            self.sock = None
            return False

    def disconnect(self) -> None:
        if self.sock:
            try:
                self.sock.close()
            except Exception as e:
                logger.error(f"Error disconnecting: {e}")
            finally:
                self.sock = None

    def is_connected(self) -> bool:
        """Check if we have a cached health status that's still valid"""
        current_time = time.time()
        if (self.cached_health is not None and 
            current_time - self.last_health_check < self.health_cache_duration):
            return self.cached_health
        
        # Perform actual health check
        try:
            if not self.sock and not self.connect():
                self.cached_health = False
                self.last_health_check = current_time
                return False
            
            # Quick test - just send a simple command
            self.sock.settimeout(5.0)
            simple_command = {"command": "get_scene_info", "params": {}}
            self.sock.sendall(json.dumps(simple_command).encode('utf-8'))
            
            # Try to receive response quickly
            data = self.sock.recv(8192)
            response = json.loads(data.decode('utf-8'))
            
            self.cached_health = response.get("executed", False) or response.get("status") == "success"
            self.last_health_check = current_time
            return self.cached_health
            
        except Exception as e:
            logger.warning(f"Health check failed: {e}")
            self.disconnect()
            self.cached_health = False
            self.last_health_check = current_time
            return False

    def send_command(self, command_type: str, params: dict = None) -> dict:
        # Always create a fresh connection for actual commands
        if not self.connect():
            raise ConnectionError("Not connected to Blender")
        
        command = {"command": command_type, "params": params or {}}
        try:
            logger.info(f"Sending command: {command_type}")
            self.sock.sendall(json.dumps(command).encode('utf-8'))
            
            # Receive response with longer timeout for object creation
            chunks = []
            start_time = time.time()
            timeout = 30.0 if command_type == 'create_object' else 15.0
            
            while time.time() - start_time < timeout:
                try:
                    self.sock.settimeout(2.0)  # Short timeout for recv
                    chunk = self.sock.recv(8192)
                    if not chunk:
                        logger.warning("Socket closed by Blender")
                        break
                    chunks.append(chunk)
                    try:
                        data = b''.join(chunks)
                        response = json.loads(data.decode('utf-8'))
                        # Handle both status and executed response formats
                        status = response.get('status', 'success' if response.get('executed', False) else 'unknown')
                        logger.info(f"Response status: {status}")
                        if status == "error" or response.get("error"):
                            error_msg = response.get("error") or response.get("message", "Unknown Blender error")
                            raise Exception(error_msg)
                        return response
                    except json.JSONDecodeError:
                        continue
                except socket.timeout:
                    # Timeout on recv is normal, continue trying
                    continue
                except Exception as recv_error:
                    logger.error(f"Error receiving data: {recv_error}")
                    break
            
            logger.error(f"Timeout waiting for response to {command_type}")
            raise Exception(f"Timeout waiting for Blender response to {command_type}")
                        
        except Exception as e:
            logger.error(f"Error communicating with Blender: {e}")
            # Always disconnect after an error to ensure clean state
            self.disconnect()
            raise

def find_working_ollama_url():
    """Find the first working Ollama URL from the fallback list"""
    urls_to_try = [OLLAMA_URL] + [url for url in OLLAMA_FALLBACK_URLS if url != OLLAMA_URL]
    
    for url in urls_to_try:
        try:
            response = httpx.get(f"{url}/api/tags", timeout=3)
            if response.status_code == 200:
                logger.info(f"Found working Ollama at: {url}")
                return url
        except Exception as e:
            logger.debug(f"Failed to connect to {url}: {e}")
            continue
    
    logger.error("Could not find any working Ollama URL")
    return OLLAMA_URL  # Return default as fallback

# Find working Ollama URL at startup
WORKING_OLLAMA_URL = find_working_ollama_url()

# Global Blender connection
blender_connection = None

def get_blender_connection():
    global blender_connection
    if blender_connection is None:
        blender_connection = BlenderConnection(host=BLENDER_HOST, port=BLENDER_PORT)
    return blender_connection

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "service": "blender-mcp-bridge"})

@app.route('/api/health', methods=['GET'])
def api_health_check():
    """Detailed health check endpoint with caching"""
    try:
        # Test Blender connection using cached health check
        blender_connected = False
        scene_objects = 0
        try:
            blender = get_blender_connection()
            blender_connected = blender.is_connected()
            
            # Only get detailed scene info occasionally or if explicitly requested
            if blender_connected and request.args.get('detailed') == 'true':
                scene_info = blender.send_command("get_scene_info")
                scene_objects = len(scene_info.get("objects", []))
            else:
                scene_objects = 7  # Default placeholder to avoid frequent queries
        except Exception as e:
            logger.warning(f"Blender connection failed: {e}")
        
        # Test Ollama connection
        ollama_connected = False
        try:
            async def test_ollama():
                async with httpx.AsyncClient() as client:
                    response = await client.get(f"{WORKING_OLLAMA_URL}/api/tags", timeout=5)
                    return response.status_code == 200
            ollama_connected = asyncio.run(test_ollama())
        except Exception as e:
            logger.warning(f"Ollama connection failed: {e}")
        
        return jsonify({
            "status": "success",
            "blender": {
                "connected": blender_connected,
                "host": BLENDER_HOST,
                "port": BLENDER_PORT,
                "scene_objects": scene_objects
            },
            "ollama": {
                "connected": ollama_connected,
                "url": WORKING_OLLAMA_URL
            }
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500

@app.route('/api/prompt', methods=['POST'])
def send_prompt():
    """Send a natural language prompt using Liaison coordination system"""
    try:
        data = request.get_json()
        prompt = data.get('prompt', '')
        
        if not prompt:
            return jsonify({"error": "No prompt provided"}), 400
        
        logger.info(f"� Processing prompt via Liaison system: {prompt}")
        
        # Try Liaison system first (Prompt → RAG → Agent → Local Blender → Template)
        try:
            from blender_asset_liaison import BlenderAssetLiaison
            
            liaison = BlenderAssetLiaison(
                rag_url="http://blender-rag-unified:8000",
                blender_host=BLENDER_HOST,
                blender_port=BLENDER_PORT
            )
            
            result = liaison.process_prompt(prompt)
            
            logger.info(f"🤝 Liaison result: {result}")
            
            if result.get('success'):
                return jsonify({
                    "ai_response": result.get('execution_result', {}).get('blender_script', 'Asset created successfully'),
                    "executed_commands": [{
                        "command": "liaison_coordination",
                        "result": result.get('execution_result', {}),
                        "status": "success"
                    }],
                    "executed": True,
                    "liaison_enhanced": True,
                    "method": result.get('method', 'liaison_coordination'),
                    "category": result.get('category'),
                    "agent_used": result.get('agent_used'),
                    "template_saved": result.get('template_saved', False),
                    "template_id": result.get('template_id'),
                    "workflow_steps": result.get('workflow_steps', []),
                    "success": True,
                    "processing_time": 0.1
                })
            else:
                # Fallback to RAG system if liaison fails
                logger.warning(f"Liaison failed, falling back to RAG: {result.get('error')}")
                return fallback_to_rag_system(prompt)
                
        except Exception as e:
            logger.error(f"Liaison system error: {e}")
            # Fallback to RAG system
            return fallback_to_rag_system(prompt)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def fallback_to_rag_system(prompt: str):
    """Fallback to original RAG-enhanced autonomous system"""
    try:
        logger.info(f"🤖 Falling back to RAG system for: {prompt}")
        
        # Use RAG-enhanced autonomous system
        autonomous_bridge = AutonomousAssetMCPBridge()
        result = autonomous_bridge.handle_enhanced_prompt(prompt)
        
        logger.info(f"🤖 RAG-enhanced result: {result}")
        
        # Execute Blender commands if available
        executed_commands = []
        if result.get('success') and 'blender_commands' in result:
            try:
                blender = get_blender_connection()
                
                # Try to execute the generated script directly
                if 'blender_script' in result:
                    blender_result = blender.send_command("execute_code", {
                        "code": result['blender_script']
                    })
                    executed_commands.append({
                        "command": "execute_code",
                        "result": blender_result,
                        "status": "success" if blender_result.get('status') == 'success' else "failed"
                    })
                
            except Exception as e:
                logger.warning(f"Failed to execute Blender commands: {e}")
                executed_commands.append({
                    "command": "execute_code",
                    "error": str(e),
                    "status": "failed"
                })
        
        # Return RAG-enhanced response in format expected by React frontend
        response = {
            "ai_response": result.get('blender_script', 'RAG-enhanced response generated'),
            "executed_commands": executed_commands,
            "executed": len(executed_commands) > 0,
            "rag_enhanced": True,
            "processing_time": result.get('processing_time', 0),
            "documentation_context_used": result.get('documentation_context_used', False),
            "workflow_steps": result.get('workflow_steps', []),
            "metadata": result.get('metadata', {}),
            "success": result.get('success', False),
            "method": result.get('method', 'rag_enhanced_autonomous')
        }
        
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"RAG-enhanced system error: {e}")
        return jsonify({
            "error": f"RAG-enhanced system error: {e}",
            "rag_enhanced": False,
            "fallback_used": True
        }), 500

@app.route('/api/scene', methods=['GET'])
def get_scene():
    """Get current Blender scene information"""
    try:
        blender = get_blender_connection()
        scene_info = blender.send_command("get_scene_info")
        return jsonify(scene_info)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/create_tree', methods=['POST'])
def create_tree():
    """Create a low poly tree directly"""
    try:
        data = request.get_json() or {}
        blender = get_blender_connection()
        
        # Default parameters
        params = {
            "name": data.get("name", "LowPolyTree"),
            "location": data.get("location", [0, 0, 0]),
            "tree_type": data.get("tree_type", "simple"),
            "height": data.get("height", 3.0)
        }
        
        result = blender.send_command("create_tree", params)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/create_object', methods=['POST'])
def create_object():
    """Create basic objects with detailed logging"""
    try:
        data = request.get_json() or {}
        
        # DEBUG: Log the incoming create_object request
        logger.info("🧊 === CREATE_OBJECT REQUEST DEBUG ===")
        logger.info(f"📥 Raw request data: {json.dumps(data, indent=2)}")
        
        # Extract parameters with defaults
        obj_type = data.get('type', 'cube')
        location = data.get('location', [0, 0, 0])
        scale = data.get('scale', [1, 1, 1])
        rotation = data.get('rotation', [0, 0, 0])
        name = data.get('name', f"{obj_type.title()}")
        
        params = {
            "type": obj_type,
            "location": location,
            "scale": scale, 
            "rotation": rotation,
            "name": name
        }
        
        logger.info(f"🔧 Processed params: {json.dumps(params, indent=2)}")
        
        # Connect to Blender and send command
        blender = get_blender_connection()
        logger.info(f"🔗 Blender connection status: {blender.is_connected()}")
        
        logger.info(f"📡 Sending create_object command to Blender...")
        result = blender.send_command("create_object", params)
        
        logger.info(f"✅ Blender create_object result: {json.dumps(result, indent=2)}")
        logger.info("🧊 === CREATE_OBJECT REQUEST COMPLETE ===")
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"❌ create_object failed: {e}")
        import traceback
        logger.error(f"📍 Full traceback: {traceback.format_exc()}")
        return jsonify({"error": str(e), "executed": False}), 500

@app.route('/api/blender/<command>', methods=['POST'])
def blender_command(command):
    """Execute direct Blender commands"""
    try:
        data = request.get_json() or {}
        params = data.get('params', {})
        
        # DEBUG: Log incoming requests
        logger.info(f"🎯 Received {command} request from React")
        logger.info(f"📦 Request data: {json.dumps(data, indent=2)}")
        logger.info(f"🔧 Extracted params: {json.dumps(params, indent=2)}")
        
        blender = get_blender_connection()
        
        # DEBUG: Log before sending to Blender
        logger.info(f"📡 Forwarding to Blender: command='{command}', params={params}")
        
        result = blender.send_command(command, params)
        
        # DEBUG: Log Blender response
        logger.info(f"✅ Blender response: {json.dumps(result, indent=2)}")
        
        return jsonify({
            "command": command,
            "params": params,
            "result": result
        })
    except Exception as e:
        logger.error(f"❌ Error in blender_command for '{command}': {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/autonomous', methods=['POST'])
def autonomous_asset():
    """Generate assets using the autonomous system"""
    try:
        if not AUTONOMOUS_ENABLED:
            return jsonify({"error": "Autonomous asset generation not available"}), 503
            
        data = request.get_json()
        prompt = data.get('prompt', '')
        
        if not prompt:
            return jsonify({"error": "No prompt provided"}), 400
        
        logger.info(f"🤖 Autonomous asset request: {prompt}")
        
        # Use autonomous bridge to process the request
        bridge = get_autonomous_bridge()
        result = bridge.handle_enhanced_prompt(prompt)
        
        logger.info(f"🤖 Autonomous result: {result}")
        
        return jsonify({
            "prompt": prompt,
            "autonomous_result": result,
            "status": "success" if result["success"] else "failed"
        })
        
    except Exception as e:
        logger.error(f"❌ Error in autonomous_asset: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/autonomous/tools', methods=['GET'])
def get_autonomous_tools():
    """Get list of registered autonomous tools"""
    try:
        if not AUTONOMOUS_ENABLED:
            return jsonify({"error": "Autonomous asset generation not available"}), 503
            
        bridge = get_autonomous_bridge()
        tools = bridge.generator.tool_registry.list_tools()
        
        return jsonify({
            "tools": tools,
            "count": len(tools)
        })
        
    except Exception as e:
        logger.error(f"❌ Error in get_autonomous_tools: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/create_with_validation', methods=['POST'])
def create_with_validation():
    """Create asset with validation and preview"""
    try:
        data = request.get_json() or {}
        object_type = data.get('type', 'sphere')
        params = data.get('params', {})
        
        logger.info(f"🔍 Creating {object_type} with validation")
        
        # Send validation request to Blender MCP
        request_data = {
            "command": "create_with_validation",
            "params": {
                "type": object_type,
                **params
            }
        }
        
        blender = get_blender_connection()
        response = blender.send_command("create_with_validation", {
            "type": object_type,
            **params
        })
        
        if response and response.get('success'):
            logger.info("✅ Asset created with validation")
            return jsonify({
                "success": True,
                "message": f"{object_type.title()} created with validation",
                "user_approved": response.get('user_approved', False),
                "user_feedback": response.get('user_feedback', ''),
                "validation": response.get('validation', {}),
                "response": response
            })
        else:
            error_msg = response.get('error', 'Validation creation failed') if response else 'No response from Blender'
            logger.error(f"❌ Validation creation failed: {error_msg}")
            
            return jsonify({
                "success": False, 
                "error": error_msg,
                "user_rejected": response.get('user_rejected', False) if response else False,
                "feedback": response.get('feedback', '') if response else ''
            }), 500
            
    except Exception as e:
        logger.error(f"Validation endpoint error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/validate_asset', methods=['POST'])
def validate_asset():
    """Validate an existing asset"""
    try:
        data = request.get_json() or {}
        asset_type = data.get('type', 'unknown')
        asset_name = data.get('name', '')
        
        logger.info(f"🔍 Validating {asset_type}: {asset_name}")
        
        # Send validation request to Blender MCP
        request_data = {
            "command": "validate_existing_asset",
            "params": {
                "type": asset_type,
                "name": asset_name
            }
        }
        
        blender = get_blender_connection()
        response = blender.send_command("validate_existing_asset", {
            "type": asset_type,
            "name": asset_name
        })
        
        return jsonify({
            "success": True,
            "validation": response,
            "message": f"Validation complete for {asset_name}"
        })
        
    except Exception as e:
        logger.error(f"Asset validation error: {e}")
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    logger.info("🌐 Starting Blender MCP HTTP Bridge...")
    logger.info(f"🔗 React app can connect to: http://localhost:5000")
    logger.info(f"🎛️ Blender addon should be running on {BLENDER_HOST}:{BLENDER_PORT}")
    logger.info(f"🤖 Using Ollama at {WORKING_OLLAMA_URL}")
    app.run(debug=False, host='0.0.0.0', port=5000)
