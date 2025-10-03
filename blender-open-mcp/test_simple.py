#!/usr/bin/env python3
"""
Simple test using basic Blender commands that should work
"""

import socket
import json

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
        
        print(f"Sending: {command}")
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(4096).decode('utf-8')
        sock.close()
        
        return json.loads(response)
    except Exception as e:
        return {"error": str(e), "executed": False}

def test_scene_info():
    """Test scene information - this should work"""
    print("🔍 Testing Scene Info (should work)")
    result = send_blender_command("get_scene_info", {})
    
    if result.get("executed"):
        print("✅ Scene info successful!")
        print(f"Objects in scene: {len(result.get('scene_info', {}).get('objects', []))}")
        print(f"Current objects: {result.get('scene_info', {}).get('objects', [])}")
        return True
    else:
        print(f"❌ Scene info failed: {result}")
        return False

def test_simple_commands():
    """Test which commands are available"""
    print("\n🧪 Testing Available Commands")
    
    # List of commands to test
    commands_to_test = [
        "get_scene_info",
        "create_object", 
        "create_tree",
        "create_building",
        "smart_create",
        "create_intelligent_object",
        "create_procedural_material",
        "setup_lighting_environment",
        "analyze_scene"
    ]
    
    available_commands = []
    
    for cmd in commands_to_test:
        try:
            # Send a minimal test (empty params should at least give us a proper error)
            result = send_blender_command(cmd, {})
            
            if "Unknown command" not in result.get("error", ""):
                available_commands.append(cmd)
                print(f"✅ {cmd} - Available")
            else:
                print(f"❌ {cmd} - Not available")
        except Exception as e:
            print(f"❌ {cmd} - Error: {e}")
    
    print(f"\nAvailable commands: {available_commands}")
    return available_commands

if __name__ == "__main__":
    print("🔧 Simple Blender MCP Test")
    print("=" * 30)
    
    # Test scene info first
    if test_scene_info():
        # Test available commands
        available_commands = test_simple_commands()
        
        if available_commands:
            print(f"\n🎉 Found {len(available_commands)} working commands!")
        else:
            print("\n❌ No commands working properly")
    else:
        print("\n❌ Cannot connect to Blender MCP")
