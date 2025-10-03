#!/usr/bin/env python3
"""
SIMPLE CONNECTION TEST - Debug Blender Connection Issues
========================================================

This test tries to understand why Blender disconnects after one object.
"""

import socket
import json
import time

def test_connection():
    print("🔍 SIMPLE CONNECTION TEST")
    print("=" * 40)
    
    # Test 1: Basic Connection
    print("Test 1: Basic Connection")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect(('localhost', 9876))
        print("✅ Connected successfully")
        
        # Test 2: Scene Info (should be safe)
        print("\\nTest 2: Scene Info")
        message = {"command": "get_scene_info", "params": {}}
        data = json.dumps(message).encode('utf-8')
        sock.send(data)
        
        response = sock.recv(8192)
        result = json.loads(response.decode('utf-8'))
        print(f"✅ Scene info received: {len(str(result))} characters")
        
        # Test 3: Single Cube Creation
        print("\\nTest 3: Single Cube Creation")
        message = {"command": "create_object", "params": {"type": "cube", "name": "TestCube"}}
        data = json.dumps(message).encode('utf-8')
        sock.send(data)
        
        response = sock.recv(8192)
        result = json.loads(response.decode('utf-8'))
        
        if "error" in result:
            print(f"❌ Cube creation failed: {result['error']}")
        else:
            print(f"✅ Cube created successfully")
        
        # Test 4: Second Scene Info (test if connection still works)
        print("\\nTest 4: Second Scene Info (after cube)")
        message = {"command": "get_scene_info", "params": {}}
        data = json.dumps(message).encode('utf-8')
        sock.send(data)
        
        try:
            response = sock.recv(8192)
            result = json.loads(response.decode('utf-8'))
            print(f"✅ Second scene info received: connection still alive")
        except Exception as e:
            print(f"❌ Connection lost after cube creation: {e}")
        
        # Test 5: Second Cube Creation
        print("\\nTest 5: Second Cube Creation")
        try:
            message = {"command": "create_object", "params": {"type": "cube", "name": "TestCube2", "location": [2, 0, 0]}}
            data = json.dumps(message).encode('utf-8')
            sock.send(data)
            
            response = sock.recv(8192)
            result = json.loads(response.decode('utf-8'))
            
            if "error" in result:
                print(f"❌ Second cube creation failed: {result['error']}")
            else:
                print(f"✅ Second cube created successfully")
        except Exception as e:
            print(f"❌ Failed to create second cube: {e}")
        
        sock.close()
        
    except Exception as e:
        print(f"❌ Connection test failed: {e}")

if __name__ == "__main__":
    test_connection()
