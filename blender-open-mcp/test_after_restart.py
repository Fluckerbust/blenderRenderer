#!/usr/bin/env python3
"""
Quick restart workflow to reload the fixed enhanced addon
"""

import socket
import json
import time

def send_blender_command(command, params, port=9876, timeout=10):
    """Send command to Blender MCP server"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(('localhost', port))
        
        message = {"command": command, "params": params}
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(8192).decode('utf-8')
        sock.close()
        
        return json.loads(response)
    except Exception as e:
        return {"error": str(e), "executed": False}

def test_after_restart():
    """Quick test after addon restart"""
    print("🔄 Testing After Addon Restart")
    print("=" * 32)
    
    # Test 1: Simple object creation
    result = send_blender_command("create_object", {
        "type": "cube",
        "location": [0, 0, 0],
        "name": "Test_Cube_Fixed"
    })
    
    if result.get("executed"):
        print("✅ Object creation FIXED!")
        print(f"   Created: {result.get('object_name', 'Test_Cube_Fixed')}")
        
        # Test 2: Intelligent object
        result2 = send_blender_command("create_intelligent_object", {
            "type": "tree",
            "subtype": "oak",
            "location": [3, 0, 0],
            "name": "Test_Oak_Fixed"
        })
        
        if result2.get("executed"):
            print("✅ Intelligent objects FIXED!")
            print(f"   Components: {len(result2.get('objects', []))}")
        else:
            print(f"⚠️  Intelligent objects: {result2.get('error', '')[:30]}...")
        
        # Test 3: Material assignment
        result3 = send_blender_command("create_procedural_material", {
            "type": "metal",
            "name": "Test_Metal",
            "target_object": "Test_Cube_Fixed"
        })
        
        if result3.get("executed"):
            print("✅ Material assignment working!")
        else:
            print(f"⚠️  Materials: {result3.get('error', '')[:30]}...")
            
        return True
    else:
        print(f"❌ Still broken: {result.get('error', '')[:50]}...")
        return False

def restart_instructions():
    """Show restart instructions"""
    print("🔄 ADDON RESTART REQUIRED")
    print("=" * 27)
    print()
    print("To apply the context fixes:")
    print("1. In Blender, go to Edit → Preferences → Add-ons")
    print("2. Find 'Blender Open MCP' and DISABLE it")
    print("3. Click 'Refresh' button")
    print("4. Re-ENABLE 'Blender Open MCP'")
    print("5. Close Preferences")
    print()
    print("OR alternatively:")
    print("1. Close Blender completely")
    print("2. Restart Blender")
    print("3. Re-enable the addon")
    print()
    print("The enhanced addon with fixed context is ready!")
    print("After restart, run: python test_after_restart.py")

if __name__ == "__main__":
    print("🚀 TESTING ENHANCED SYSTEM AFTER RESTART")
    print("=" * 41)
    
    # Try the test first
    success = test_after_restart()
    
    if not success:
        print()
        restart_instructions()
        print()
        print("💡 Once restarted, this script will validate all fixes!")
