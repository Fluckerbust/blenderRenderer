#!/usr/bin/env python3
"""
Test current Blender MCP system before testing enhanced features
"""

import socket
import json
import time

def send_blender_command(command, params, port=9876, timeout=10):
    """Send command to Blender MCP server and return response"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(('localhost', port))
        
        message = {
            "command": command,
            "params": params
        }
        
        print(f"Sending: {command} with params: {params}")
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(4096).decode('utf-8')
        sock.close()
        
        return json.loads(response)
    except Exception as e:
        return {"error": str(e), "executed": False}

def test_current_system():
    """Test current system capabilities"""
    print("🔍 Testing Current Blender MCP System")
    print("=" * 40)
    
    # Test basic connection
    print("\n1. Testing connection...")
    result = send_blender_command("get_scene_info", {})
    if not result.get("executed"):
        print(f"❌ Connection failed: {result}")
        return
    print("✅ Connection successful!")
    
    # Test current object creation
    print("\n2. Testing current object creation...")
    
    # Test basic cube
    result = send_blender_command("create_object", {
        "type": "cube",
        "location": [0, 0, 0],
        "name": "Test_Cube"
    })
    print(f"Cube: {result}")
    
    # Test current tree creation
    result = send_blender_command("create_tree", {
        "type": "oak",
        "location": [5, 0, 0],
        "height": 4.0
    })
    print(f"Tree: {result}")
    
    # Test current building creation
    result = send_blender_command("create_building", {
        "type": "house",
        "location": [10, 0, 0],
        "floors": 2
    })
    print(f"Building: {result}")
    
    # Test smart create
    result = send_blender_command("smart_create", {
        "description": "a red sports car",
        "location": [15, 0, 0]
    })
    print(f"Smart Create: {result}")
    
    print("\n3. Getting final scene info...")
    result = send_blender_command("get_scene_info", {})
    print(f"Final scene: {result}")

if __name__ == "__main__":
    test_current_system()
