#!/usr/bin/env python3
"""
Simple test script for enhanced Blender MCP
Tests basic enhanced functionality first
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
        
        print(f"Sending: {json.dumps(message, indent=2)}")
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(4096).decode('utf-8')
        sock.close()
        
        return json.loads(response)
    except Exception as e:
        return {"error": str(e), "executed": False}

def test_connection():
    """Test basic connection to Blender"""
    print("Testing connection to Blender MCP...")
    result = send_blender_command("get_scene_info", {})
    if result.get("executed"):
        print("✅ Connection successful!")
        return True
    else:
        print(f"❌ Connection failed: {result}")
        return False

def test_enhanced_tree():
    """Test enhanced tree creation"""
    print("\n=== Testing Enhanced Tree Creation ===")
    
    result = send_blender_command("create_intelligent_object", {
        "type": "oak",
        "location": [0, 0, 0],
        "height": 6.0,
        "name": "Enhanced_Oak_Tree",
        "auto_material": True
    })
    
    print(f"Tree creation result: {json.dumps(result, indent=2)}")
    return result.get("executed", False)

def test_enhanced_building():
    """Test enhanced building creation"""
    print("\n=== Testing Enhanced Building Creation ===")
    
    result = send_blender_command("create_intelligent_object", {
        "type": "building",
        "subtype": "house",
        "location": [10, 0, 0],
        "floors": 2,
        "width": 8.0,
        "depth": 6.0,
        "name": "Enhanced_House"
    })
    
    print(f"Building creation result: {json.dumps(result, indent=2)}")
    return result.get("executed", False)

def test_procedural_material():
    """Test procedural material creation"""
    print("\n=== Testing Procedural Material ===")
    
    result = send_blender_command("create_procedural_material", {
        "type": "metal",
        "name": "Enhanced_Metal",
        "target_object": "Enhanced_House"
    })
    
    print(f"Material creation result: {json.dumps(result, indent=2)}")
    return result.get("executed", False)

def test_basic_lighting():
    """Test basic lighting setup"""
    print("\n=== Testing Lighting Setup ===")
    
    result = send_blender_command("setup_lighting_environment", {
        "type": "three_point",
        "intensity": 10.0
    })
    
    print(f"Lighting setup result: {json.dumps(result, indent=2)}")
    return result.get("executed", False)

def test_scene_analysis():
    """Test scene analysis"""
    print("\n=== Testing Scene Analysis ===")
    
    result = send_blender_command("analyze_scene", {
        "type": "basic"
    })
    
    print(f"Scene analysis result: {json.dumps(result, indent=2)}")
    return result.get("executed", False)

def run_basic_tests():
    """Run basic tests of enhanced functionality"""
    print("🧪 Starting Basic Enhanced Blender MCP Tests")
    print("=" * 50)
    
    # Test connection first
    if not test_connection():
        print("❌ Cannot connect to Blender. Make sure:")
        print("1. Blender is running")
        print("2. Enhanced addon is installed and enabled")
        print("3. MCP server is started")
        return
    
    # Run tests
    tests = [
        ("Enhanced Tree", test_enhanced_tree),
        ("Enhanced Building", test_enhanced_building),
        ("Procedural Material", test_procedural_material),
        ("Lighting Setup", test_basic_lighting),
        ("Scene Analysis", test_scene_analysis)
    ]
    
    results = {}
    for test_name, test_func in tests:
        try:
            print(f"\n🔧 Running {test_name} test...")
            results[test_name] = test_func()
            time.sleep(1)  # Give Blender time to process
        except Exception as e:
            print(f"❌ {test_name} test failed: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {test_name}: {status}")
    
    passed_count = sum(results.values())
    total_count = len(results)
    print(f"\nOverall: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("🎉 All tests passed! Enhanced system is working.")
    else:
        print("⚠️  Some tests failed. Check Blender console for errors.")

if __name__ == "__main__":
    run_basic_tests()
