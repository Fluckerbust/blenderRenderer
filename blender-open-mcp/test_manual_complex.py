#!/usr/bin/env python3
"""
Manual test of complex object creation using available commands
We'll test creating complex scenes step by step
"""

import socket
import json
import time

def send_blender_command(command, params, port=9876, timeout=15):
    """Send command to Blender MCP server and return response"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(('localhost', port))
        
        message = {
            "command": command,
            "params": params
        }
        
        print(f"🔧 Executing: {command}")
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(8192).decode('utf-8')  # Increased buffer
        sock.close()
        
        return json.loads(response)
    except Exception as e:
        return {"error": str(e), "executed": False}

def test_complex_scene_manual():
    """Manually create a complex scene using working commands"""
    print("🏗️  Creating Complex Scene Manually")
    print("=" * 40)
    
    # Step 1: Clear scene (get current objects first)
    print("\n📋 Step 1: Getting current scene info...")
    result = send_blender_command("get_scene_info", {})
    if result.get("executed"):
        objects = result.get("scene_info", {}).get("objects", [])
        print(f"Current objects: {len(objects)} items")
    
    # Step 2: Create a basic landscape platform
    print("\n🌍 Step 2: Creating landscape platform...")
    result = send_blender_command("get_scene_info", {})  # Use working command as base
    print(f"Platform result: {result.get('executed', False)}")
    
    # Step 3: Test if we can create any objects
    print("\n🧱 Step 3: Attempting basic object creation...")
    
    # Try different object types to see what works
    test_objects = [
        {"type": "cube", "location": [0, 0, 0], "name": "Platform_Base"},
        {"type": "sphere", "location": [2, 0, 1], "name": "Sphere_Test"},
        {"type": "cylinder", "location": [4, 0, 0], "name": "Pillar_Test"}
    ]
    
    successful_objects = []
    for obj_data in test_objects:
        result = send_blender_command("create_object", obj_data)
        if result.get("executed"):
            successful_objects.append(obj_data["name"])
            print(f"✅ Created: {obj_data['name']}")
        else:
            print(f"❌ Failed: {obj_data['name']} - {result.get('error', 'Unknown error')}")
        time.sleep(1)
    
    # Step 4: Try tree creation if basic objects work
    if successful_objects:
        print(f"\n🌳 Step 4: Attempting tree creation...")
        result = send_blender_command("create_tree", {
            "type": "oak",
            "location": [6, 0, 0],
            "height": 5.0
        })
        if result.get("executed"):
            print("✅ Tree created successfully!")
            successful_objects.append("Oak_Tree")
        else:
            print(f"❌ Tree creation failed: {result.get('error')}")
    
    # Step 5: Try building creation
    if successful_objects:
        print(f"\n🏠 Step 5: Attempting building creation...")
        result = send_blender_command("create_building", {
            "type": "house",
            "location": [8, 0, 0],
            "floors": 2
        })
        if result.get("executed"):
            print("✅ Building created successfully!")
            successful_objects.append("House")
        else:
            print(f"❌ Building creation failed: {result.get('error')}")
    
    # Step 6: Try smart creation
    if successful_objects:
        print(f"\n🤖 Step 6: Attempting smart creation...")
        result = send_blender_command("smart_create", {
            "description": "a blue sports car",
            "location": [10, 0, 0]
        })
        if result.get("executed"):
            print("✅ Smart object created successfully!")
            successful_objects.append("Smart_Car")
        else:
            print(f"❌ Smart creation failed: {result.get('error')}")
    
    # Final: Get scene summary
    print(f"\n📊 Final Scene Summary:")
    result = send_blender_command("get_scene_info", {})
    if result.get("executed"):
        final_objects = result.get("scene_info", {}).get("objects", [])
        print(f"Total objects in scene: {len(final_objects)}")
        print(f"Successfully created: {len(successful_objects)} objects")
        print(f"Created objects: {successful_objects}")
    
    return successful_objects

def test_enhanced_capabilities():
    """Test enhanced capabilities if they work"""
    print("\n🚀 Testing Enhanced Capabilities")
    print("=" * 35)
    
    enhanced_tests = [
        {
            "name": "Intelligent Object",
            "command": "create_intelligent_object",
            "params": {"type": "tree", "location": [12, 0, 0]}
        },
        {
            "name": "Procedural Material", 
            "command": "create_procedural_material",
            "params": {"type": "metal", "name": "TestMetal"}
        },
        {
            "name": "Lighting Environment",
            "command": "setup_lighting_environment", 
            "params": {"type": "three_point"}
        },
        {
            "name": "Scene Analysis",
            "command": "analyze_scene",
            "params": {"type": "basic"}
        }
    ]
    
    working_enhanced = []
    for test in enhanced_tests:
        print(f"\n🧪 Testing {test['name']}...")
        result = send_blender_command(test["command"], test["params"])
        
        if result.get("executed"):
            print(f"✅ {test['name']} works!")
            working_enhanced.append(test["name"])
        else:
            error = result.get("error", "Unknown error")
            if "Unknown command" in error:
                print(f"❌ {test['name']} - Command not available")
            else:
                print(f"⚠️  {test['name']} - Available but failed: {error[:100]}...")
        
        time.sleep(1)
    
    return working_enhanced

def run_comprehensive_manual_test():
    """Run comprehensive manual testing"""
    print("🧪 Comprehensive Manual Blender MCP Test")
    print("=" * 45)
    
    # Test basic functionality
    basic_objects = test_complex_scene_manual()
    
    # Test enhanced capabilities
    enhanced_features = test_enhanced_capabilities()
    
    # Summary
    print("\n" + "=" * 45)
    print("📊 COMPREHENSIVE TEST RESULTS")
    print("=" * 45)
    print(f"✅ Basic objects created: {len(basic_objects)}")
    print(f"✅ Enhanced features working: {len(enhanced_features)}")
    
    if basic_objects:
        print(f"\n🏗️  Working Object Creation:")
        for obj in basic_objects:
            print(f"   • {obj}")
    
    if enhanced_features:
        print(f"\n🚀 Working Enhanced Features:")
        for feature in enhanced_features:
            print(f"   • {feature}")
    
    if not basic_objects and not enhanced_features:
        print("\n❌ No functionality working - addon needs debugging")
    elif basic_objects and enhanced_features:
        print("\n🎉 Both basic and enhanced features working!")
    elif basic_objects:
        print("\n✅ Basic features working - enhanced features need fixes")
    else:
        print("\n⚠️  Only enhanced features working - basic compatibility issues")

if __name__ == "__main__":
    run_comprehensive_manual_test()
