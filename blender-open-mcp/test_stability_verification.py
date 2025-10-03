#!/usr/bin/env python3
"""
STABILITY VERIFICATION TEST
===========================
This test verifies that the new stability-focused addon prevents crashes
and provides reliable basic functionality.
"""

import socket
import json
import time

def test_connection():
    """Test basic connection"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect(('localhost', 9876))
        sock.close()
        return True
    except:
        return False

def safe_command(command, params, timeout=15):
    """Send command with basic error handling"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(('localhost', 9876))
        
        message = {"command": command, "params": params}
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(8192).decode('utf-8')
        sock.close()
        
        result = json.loads(response)
        time.sleep(1.0)  # Conservative delay
        
        return result
    except Exception as e:
        return {"error": str(e), "executed": False}

def run_stability_test():
    """Run basic stability verification"""
    print("🛡️  STABILITY VERIFICATION TEST")
    print("="*40)
    print("Testing new stability-focused addon")
    print()
    
    # Test 1: Connection
    print("1. Testing connection...")
    if test_connection():
        print("   ✅ Connection successful")
    else:
        print("   ❌ Connection failed - restart Blender and enable stability addon")
        return False
    
    # Test 2: Basic object creation
    print("\n2. Testing basic object creation...")
    for i in range(3):
        result = safe_command("create_object", {
            "type": "cube",
            "location": [i*2, 0, 0],
            "name": f"Stability_Test_{i+1}"
        })
        
        if result.get("executed"):
            print(f"   ✅ Object {i+1} created successfully")
        else:
            print(f"   ❌ Object {i+1} failed: {result.get('error', '')[:40]}...")
    
    # Test 3: Material creation
    print("\n3. Testing basic material creation...")
    materials = ["metal", "glass", "plastic"]
    for mat_type in materials:
        result = safe_command("create_procedural_material", {
            "type": mat_type,
            "name": f"Stability_{mat_type}"
        })
        
        if result.get("executed"):
            print(f"   ✅ {mat_type} material created")
        else:
            print(f"   ❌ {mat_type} failed: {result.get('error', '')[:40]}...")
    
    # Test 4: Scene info
    print("\n4. Testing scene info...")
    result = safe_command("get_scene_info", {})
    if result.get("executed"):
        scene_info = result.get("scene_info", {})
        print(f"   ✅ Scene info retrieved")
        print(f"      Objects: {scene_info.get('object_count', 0)}")
        print(f"      Materials: {scene_info.get('material_count', 0)}")
    else:
        print(f"   ❌ Scene info failed: {result.get('error', '')[:40]}...")
    
    print("\n🎯 STABILITY TEST COMPLETE")
    print("If no crashes occurred, the stability addon is working!")

if __name__ == "__main__":
    run_stability_test()
