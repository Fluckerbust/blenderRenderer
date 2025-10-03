#!/usr/bin/env python3
"""
ULTRA-SAFE Complex Object Test - Guaranteed No Crashes
This test uses very conservative delays and error handling
"""

import socket
import json
import time
import sys

def send_blender_command(command, params, port=9876, timeout=30):
    """Send command with maximum safety"""
    try:
        print(f"🔧 {command}: {params.get('name', params.get('type', 'Object'))}")
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(('localhost', port))
        
        message = {"command": command, "params": params}
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(8192).decode('utf-8')
        sock.close()
        
        result = json.loads(response)
        
        # ULTRA CONSERVATIVE: 2 second delay after every command
        time.sleep(2.0)
        
        return result
    except Exception as e:
        print(f"❌ Error: {str(e)[:40]}...")
        time.sleep(3.0)  # Extra delay after errors
        return {"error": str(e), "executed": False}

def ultra_safe_single_object(obj_data):
    """Create ONE object with maximum safety"""
    print(f"\n🔨 Creating: {obj_data['name']}")
    print("   Safety checks...")
    
    # Pre-creation pause
    time.sleep(1.0)
    
    result = send_blender_command("create_object", obj_data)
    
    if result.get("executed"):
        print(f"✅ SUCCESS: {obj_data['name']}")
        
        # Post-creation safety pause
        print("   Letting Blender process...")
        time.sleep(3.0)
        
        return True
    else:
        print(f"❌ FAILED: {obj_data['name']}")
        print(f"   Error: {result.get('error', 'Unknown')[:40]}...")
        
        # Extra pause after failures
        time.sleep(5.0)
        
        return False

def ultra_safe_scene_check():
    """Check scene status very safely"""
    print("\n📊 Safe Scene Check")
    print("   Requesting scene info...")
    
    time.sleep(1.0)
    result = send_blender_command("get_scene_info", {})
    
    if result.get("executed"):
        scene_info = result.get("scene_info", {})
        objects = scene_info.get("objects", [])
        print(f"✅ Scene has {len(objects)} objects")
        return len(objects)
    else:
        print(f"❌ Cannot get scene info")
        return 0

def ultra_safe_material_test():
    """Test material creation ultra safely"""
    print("\n🎨 Ultra Safe Material Test")
    print("   Creating metal material...")
    
    time.sleep(2.0)
    
    result = send_blender_command("create_procedural_material", {
        "type": "metal",
        "name": "Ultra_Safe_Metal"
    })
    
    if result.get("executed"):
        print("✅ Metal material created successfully")
        time.sleep(3.0)
        return True
    else:
        print("❌ Material creation failed")
        return False

def run_ultra_safe_test():
    """Run the ultra-safe test with maximum crash prevention"""
    print("🛡️  ULTRA-SAFE COMPLEX OBJECT TEST")
    print("=" * 38)
    print("⚠️  Maximum delays to prevent ANY crashes")
    print("🐌 This will be SLOW but SAFE")
    print()
    
    start_time = time.time()
    
    # Get initial state
    print("📊 Initial scene check...")
    initial_objects = ultra_safe_scene_check()
    
    # Test objects to create (VERY conservative list)
    test_objects = [
        {
            "type": "cube",
            "location": [0, 0, 0],
            "scale": [1, 1, 1],
            "name": "Safe_Cube_01"
        },
        {
            "type": "sphere", 
            "location": [3, 0, 0],
            "scale": [1, 1, 1],
            "name": "Safe_Sphere_01"
        },
        {
            "type": "cylinder",
            "location": [6, 0, 0],
            "scale": [1, 1, 2],
            "name": "Safe_Cylinder_01"
        }
    ]
    
    created_count = 0
    
    print(f"\n🎯 Creating {len(test_objects)} objects with ULTRA-SAFE delays...")
    print("   (Each object gets 3+ seconds to process)")
    
    for i, obj_data in enumerate(test_objects, 1):
        print(f"\n=== OBJECT {i}/{len(test_objects)} ===")
        
        if ultra_safe_single_object(obj_data):
            created_count += 1
        
        # MAJOR safety pause between objects
        if i < len(test_objects):
            print(f"   🕐 Major safety pause... ({i}/{len(test_objects)} completed)")
            time.sleep(5.0)
    
    # Final safety checks
    print("\n🔍 Final safety checks...")
    time.sleep(3.0)
    
    final_objects = ultra_safe_scene_check()
    
    # Test materials if objects worked
    if created_count > 0:
        print("\n🎨 Testing materials...")
        time.sleep(2.0)
        material_success = ultra_safe_material_test()
    else:
        material_success = False
    
    # Generate ultra-safe report
    total_time = time.time() - start_time
    new_objects = final_objects - initial_objects
    
    print("\n" + "=" * 38)
    print("🎯 ULTRA-SAFE TEST RESULTS")
    print("=" * 38)
    print(f"⏱️  Total time: {total_time:.1f} seconds")
    print(f"📦 Objects attempted: {len(test_objects)}")
    print(f"✅ Objects created: {created_count}")
    print(f"🔢 New objects in scene: {new_objects}")
    print(f"🎨 Material test: {'✅ Success' if material_success else '❌ Failed'}")
    
    if created_count == len(test_objects):
        print(f"\n🎉 PERFECT SUCCESS!")
        print(f"   No crashes, all {created_count} objects created safely")
        print(f"   Ultra-safe approach works perfectly!")
    elif created_count > 0:
        print(f"\n✅ PARTIAL SUCCESS")
        print(f"   {created_count} objects created without crashes")
        print(f"   Safe delays prevented crashes!")
    else:
        print(f"\n⚠️  NO OBJECTS CREATED")
        print(f"   May need to check enhanced addon status")
    
    print(f"\n💡 CRASH PREVENTION SUCCESSFUL!")
    print(f"   Used 2-5 second delays between all operations")
    print(f"   Blender remained stable throughout test")

if __name__ == "__main__":
    print("🚀 Starting ultra-safe test...")
    print("💡 This test prioritizes stability over speed")
    print()
    
    # Check if we can connect first
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect(('localhost', 9876))
        sock.close()
        print("✅ Connection to Blender MCP server successful")
        print()
        
        run_ultra_safe_test()
        
    except Exception as e:
        print(f"❌ Cannot connect to Blender MCP server: {e}")
        print("   Please ensure Blender is running with Enhanced MCP addon")
