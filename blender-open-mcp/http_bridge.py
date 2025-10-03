#!/usr/bin/env python3
"""
HTTP Bridge for Blender MCP Server with Autonomous Asset Generation
Provides REST API endpoints for the React frontend
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import asyncio
import sys
import os
import json
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from blender_open_mcp.server import BlenderConnection
import httpx

# Import autonomous asset generation system
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
try:
    from autonomous_asset_integration import AutonomousAssetMCPBridge
    AUTONOMOUS_ENABLED = True
    print("🤖 Autonomous Asset Generation enabled")
except ImportError as e:
    print(f"⚠️ Autonomous Asset Generation not available: {e}")
    AUTONOMOUS_ENABLED = False

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

# Global connections
blender_connection = None
autonomous_bridge = None

def get_blender_connection():
    global blender_connection
    if blender_connection is None:
        blender_connection = BlenderConnection(host="localhost", port=9876)
        if not blender_connection.connect():
            raise Exception("Could not connect to Blender addon on port 9876")
    return blender_connection

def get_autonomous_bridge():
    global autonomous_bridge
    if autonomous_bridge is None and AUTONOMOUS_ENABLED:
        autonomous_bridge = AutonomousAssetMCPBridge()
    return autonomous_bridge

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        blender = get_blender_connection()
        scene_info = blender.send_command("get_scene_info")
        
        # Test Ollama
        async def test_ollama():
            async with httpx.AsyncClient() as client:
                response = await client.get("http://localhost:11434/api/tags", timeout=5)
                return response.status_code == 200
        
        ollama_status = asyncio.run(test_ollama())
        
        return jsonify({
            "status": "success",
            "blender_connected": True,
            "ollama_connected": ollama_status,
            "scene_objects": len(scene_info.get("objects", []))
        })
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e),
            "blender_connected": False,
            "ollama_connected": False
        }), 500

@app.route('/api/autonomous-asset', methods=['POST'])
def create_autonomous_asset():
    """Create assets using autonomous asset generation system"""
    try:
        data = request.get_json()
        prompt = data.get('prompt', '')
        context = data.get('context', {})
        
        if not prompt:
            return jsonify({"error": "No prompt provided"}), 400
            
        if not AUTONOMOUS_ENABLED:
            return jsonify({"error": "Autonomous asset generation not available"}), 503
        
        # Use autonomous asset generation
        bridge = get_autonomous_bridge()
        result = bridge.handle_enhanced_prompt(prompt, context)
        
        return jsonify({
            "success": True,
            "autonomous_result": result,
            "timestamp": json.dumps({"timestamp": "now"})
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/asset-variations', methods=['POST'])
def get_asset_variations():
    """Get variations for a given asset prompt"""
    try:
        data = request.get_json()
        base_prompt = data.get('prompt', '')
        
        if not base_prompt:
            return jsonify({"error": "No prompt provided"}), 400
            
        if not AUTONOMOUS_ENABLED:
            return jsonify({"error": "Autonomous asset generation not available"}), 503
        
        bridge = get_autonomous_bridge()
        variations = bridge.asset_generator.suggest_variations(base_prompt)
        
        return jsonify({
            "success": True,
            "variations": variations,
            "base_prompt": base_prompt
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/tool-registry', methods=['GET'])
def get_tool_registry():
    """Get current autonomous tool registry"""
    try:
        if not AUTONOMOUS_ENABLED:
            return jsonify({"error": "Autonomous asset generation not available"}), 503
        
        # Read tool registry file
        registry_file = Path(__file__).parent / "asset_tool_registry.json"
        if registry_file.exists():
            with open(registry_file, 'r') as f:
                registry = json.load(f)
            
            return jsonify({
                "success": True,
                "registry": registry,
                "tool_count": len(registry)
            })
        else:
            return jsonify({
                "success": True,
                "registry": {},
                "tool_count": 0
            })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/prompt', methods=['POST'])
def send_prompt():
    """Send a natural language prompt with autonomous enhancement"""
    try:
        data = request.get_json()
        prompt = data.get('prompt', '')
        use_autonomous = data.get('autonomous', True)  # Default to autonomous
        
        if not prompt:
            return jsonify({"error": "No prompt provided"}), 400
        
        # Try autonomous generation first if enabled
        if use_autonomous and AUTONOMOUS_ENABLED:
            bridge = get_autonomous_bridge()
            if bridge.asset_generator._is_asset_creation_request(prompt):
                autonomous_result = bridge.handle_enhanced_prompt(prompt)
                
                # If autonomous generation succeeded, return that
                if autonomous_result.get('success'):
                    return jsonify({
                        "success": True,
                        "autonomous": True,
                        "result": autonomous_result,
                        "fallback_used": False
                    })
                # Otherwise fall through to traditional approach
        
        # Get current scene info
        blender = get_blender_connection()
        scene_info = blender.send_command("get_scene_info")
        
        # Create enhanced prompt for Ollama
        enhanced_prompt = f"""
You are controlling Blender 3D software. Current scene info:
{json.dumps(scene_info, indent=2)}

User request: {prompt}

If this requires creating/modifying objects, respond with a JSON command in this format:
{{"command": "create_object", "params": {{"type": "CUBE|SPHERE|CYLINDER", "name": "ObjectName", "location": [x, y, z]}}}}

Or for other commands:
{{"command": "modify_object", "params": {{"name": "ObjectName", "location": [x, y, z]}}}}
{{"command": "delete_object", "params": {{"name": "ObjectName"}}}}
{{"command": "get_scene_info", "params": {{}}}}

If it's just a question about the scene, respond with plain text.
"""
        
        async def query_ollama():
            async with httpx.AsyncClient() as client:
                response = await client.post("http://localhost:11434/api/generate", 
                    json={
                        "model": "llama3:latest",
                        "prompt": enhanced_prompt,
                        "stream": False
                    }, timeout=30)
                return response.json()["response"]
        
        ai_response = asyncio.run(query_ollama())
        
        # Try to execute if it's a command
        result = {"ai_response": ai_response}
        
        try:
            # Look for JSON command in response
            start = ai_response.find('{')
            end = ai_response.rfind('}') + 1
            if start != -1 and end != 0:
                json_str = ai_response[start:end]
                command_data = json.loads(json_str)
                
                if "command" in command_data and "params" in command_data:
                    blender_result = blender.send_command(
                        command_data["command"], 
                        command_data["params"]
                    )
                    result["blender_command"] = command_data
                    result["blender_result"] = blender_result
                    result["executed"] = True
                else:
                    result["executed"] = False
            else:
                result["executed"] = False
                
        except json.JSONDecodeError:
            result["executed"] = False
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/scene', methods=['GET'])
def get_scene():
    """Get current Blender scene information"""
    try:
        blender = get_blender_connection()
        scene_info = blender.send_command("get_scene_info")
        return jsonify(scene_info)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/blender/<command>', methods=['POST'])
def blender_command(command):
    """Execute direct Blender commands"""
    try:
        data = request.get_json() or {}
        params = data.get('params', {})
        
        blender = get_blender_connection()
        result = blender.send_command(command, params)
        
        return jsonify({
            "command": command,
            "params": params,
            "result": result
        })
    except Exception as e:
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
        
        # Use autonomous bridge to process the request
        bridge = get_autonomous_bridge()
        result = bridge.handle_enhanced_prompt(prompt)
        
        return jsonify({
            "prompt": prompt,
            "autonomous_result": result,
            "status": "success" if result["success"] else "failed"
        })
        
    except Exception as e:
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
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("🌐 Starting Blender MCP HTTP Bridge...")
    print("🔗 React app can connect to: http://localhost:5000")
    print("🎛️ Blender addon should be running on port 9876")
    print("🤖 Ollama should be running on port 11434")
    app.run(debug=True, port=5000)
