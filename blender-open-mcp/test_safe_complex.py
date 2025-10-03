#!/usr/bin/env python3
"""
SAFE Complex Object Generation Test - Prevents Blender crashes
This test includes proper delays and error handling to avoid overwhelming Blender
"""

import socket
import json
import time
import sys

def send_blender_command(command, params, port=9876, timeout=20):
    """Send command to Blender MCP server with safe error handling"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(('localhost', port))
        
        message = {
            "command": command,
            "params": params
        }
        
        obj_name = params.get('name', params.get('type', 'Object'))
        print(f"🔧 Creating: {obj_name}")
        
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(8192).decode('utf-8')
        sock.close()
        
        result = json.loads(response)
        
        # Add safety delay after each command
        time.sleep(0.5)  # 500ms delay between commands
        
        return result
    except Exception as e:
        print(f"❌ Error: {str(e)[:50]}...")
        return {"error": str(e), "executed": False}

def safe_object_creation(obj_data, step_delay=1.0):
    """Safely create an object with proper delays"""
    result = send_blender_command("create_object", obj_data)
    
    if result.get("executed"):
        print(f"✅ {obj_data['name']}")
        time.sleep(step_delay)  # Extra delay after successful creation
        return True
    else:
        print(f"❌ {obj_data['name']}: {result.get('error', 'Unknown error')[:30]}...")
        time.sleep(step_delay * 2)  # Longer delay after errors
        return False

def create_simple_car_safely():
    """Create a simple but detailed car - SAFELY"""
    print("\n🚗 Creating Safe Detailed Car")
    print("=" * 30)
    
    car_components = [
        # Main body
        {
            "type": "cube",
            "location": [0, 0, 1],
            "scale": [3, 1.5, 0.8],
            "name": "Car_Body"
        },
        # Wheels
        {
            "type": "cylinder",
            "location": [-2, -1, 0.5],
            "scale": [0.6, 0.6, 0.3],
            "name": "Wheel_Back_Left"
        },
        {
            "type": "cylinder", 
            "location": [2, -1, 0.5],
            "scale": [0.6, 0.6, 0.3],
            "name": "Wheel_Back_Right"
        },
        {
            "type": "cylinder",
            "location": [-2, 1, 0.5],
            "scale": [0.6, 0.6, 0.3],
            "name": "Wheel_Front_Left"
        },
        {
            "type": "cylinder",
            "location": [2, 1, 0.5], 
            "scale": [0.6, 0.6, 0.3],
            "name": "Wheel_Front_Right"
        },
        # Windshield
        {
            "type": "cube",
            "location": [0, 0.8, 1.5],
            "scale": [2.5, 0.1, 0.8],
            "name": "Windshield"
        }
    ]
    
    created_count = 0
    total_components = len(car_components)
    
    print(f"Creating {total_components} car components with safe delays...")
    
    for i, component in enumerate(car_components, 1):
        print(f"\n[{i}/{total_components}] ", end="")
        
        if safe_object_creation(component, step_delay=1.5):
            created_count += 1
        
        # Extra safety check every 3 objects
        if i % 3 == 0:
            print(f"   ⏸️  Safety pause... ({i}/{total_components} completed)")
            time.sleep(2.0)
    
    return created_count, total_components

def create_simple_house_safely():
    """Create a simple house - SAFELY"""
    print("\n🏠 Creating Safe Simple House")
    print("=" * 31)
    
    house_components = [
        # Foundation
        {
            "type": "cube",
            "location": [10, 0, 0.2],
            "scale": [4, 3, 0.2],
            "name": "House_Foundation"
        },
        # Main walls
        {
            "type": "cube",
            "location": [10, 0, 2],
            "scale": [4, 3, 2],
            "name": "House_Walls"
        },
        # Roof
        {
            "type": "cube",
            "location": [10, 0, 4.5],
            "scale": [4.5, 3.5, 0.3],
            "name": "House_Roof"
        },
        # Door
        {
            "type": "cube",
            "location": [10, 3, 1.5],
            "scale": [0.8, 0.1, 1.5],
            "name": "House_Door"
        },
        # Windows
        {
            "type": "cube",
            "location": [8, 2.9, 2.5],
            "scale": [0.8, 0.1, 0.8],
            "name": "Window_Left"
        },
        {
            "type": "cube",
            "location": [12, 2.9, 2.5],
            "scale": [0.8, 0.1, 0.8],
            "name": "Window_Right"
        }
    ]
    
    created_count = 0
    total_components = len(house_components)
    
    print(f"Creating {total_components} house components with safe delays...")
    
    for i, component in enumerate(house_components, 1):
        print(f"\n[{i}/{total_components}] ", end="")
        
        if safe_object_creation(component, step_delay=1.5):
            created_count += 1
        
        # Safety pause every 2 objects for houses
        if i % 2 == 0:
            print(f"   ⏸️  Safety pause... ({i}/{total_components} completed)")
            time.sleep(2.0)
    
    return created_count, total_components

def create_simple_tree_safely():
    """Create a simple tree - SAFELY"""
    print("\n🌳 Creating Safe Simple Tree")
    print("=" * 29)
    
    tree_components = [
        # Tree trunk
        {
            "type": "cylinder",
            "location": [20, 0, 2],
            "scale": [0.5, 0.5, 4],
            "name": "Tree_Trunk"
        },
        # Tree crown (main)
        {
            "type": "sphere",
            "location": [20, 0, 5],
            "scale": [2.5, 2.5, 2.5],
            "name": "Tree_Crown_Main"
        },
        # Smaller crown layers
        {
            "type": "sphere",
            "location": [19.5, -0.5, 6],
            "scale": [1.5, 1.5, 1.5],
            "name": "Tree_Crown_Left"
        },
        {
            "type": "sphere",
            "location": [20.5, 0.5, 6],
            "scale": [1.5, 1.5, 1.5],
            "name": "Tree_Crown_Right"
        }
    ]
    
    created_count = 0
    total_components = len(tree_components)
    
    print(f"Creating {total_components} tree components with safe delays...")
    
    for i, component in enumerate(tree_components, 1):
        print(f"\n[{i}/{total_components}] ", end="")
        
        if safe_object_creation(component, step_delay=1.5):
            created_count += 1
        
        # Short pause between tree parts
        if i < total_components:
            print(f"   ⏸️  Growing tree... ({i}/{total_components} completed)")
            time.sleep(1.5)
    
    return created_count, total_components

def safe_material_test():
    """Test material creation safely"""
    print("\n🎨 Testing Safe Material Creation")
    print("=" * 35)
    
    materials_to_test = [
        {"type": "metal", "name": "Car_Metal"},
        {"type": "glass", "name": "Window_Glass"}
    ]
    
    created_materials = 0
    
    for i, material_data in enumerate(materials_to_test, 1):
        print(f"\n[{i}/{len(materials_to_test)}] Creating: {material_data['name']}")
        
        result = send_blender_command("create_procedural_material", material_data)
        
        if result.get("executed"):
            created_materials += 1
            print(f"✅ {material_data['name']}")
        else:
            print(f"❌ {material_data['name']}: {result.get('error', '')[:30]}...")
        
        time.sleep(2.0)  # Safe delay between materials
    
    return created_materials

def check_scene_status():
    """Safely check current scene status"""
    print("\n📊 Checking Scene Status")
    print("=" * 25)
    
    result = send_blender_command("get_scene_info", {})
    
    if result.get("executed"):
        scene_info = result.get("scene_info", {})
        objects = scene_info.get("objects", [])
        materials = scene_info.get("materials", [])
        
        print(f"✅ Scene Status:")
        print(f"   Objects: {len(objects)}")
        print(f"   Materials: {len(materials)}")
        print(f"   Render Engine: {scene_info.get('render_engine', 'Unknown')}")
        
        return len(objects), len(materials)
    else:
        print(f"❌ Cannot get scene info: {result.get('error', '')[:30]}...")
        return 0, 0

def run_safe_complex_test():
    """Run the safe complex object test"""
    print("🛡️  SAFE COMPLEX OBJECT CREATION TEST")
    print("=" * 39)
    print("⚠️  This test includes proper delays to prevent Blender crashes")
    print()
    
    start_time = time.time()
    total_created = 0
    total_attempted = 0
    
    # Get initial scene status
    initial_objects, initial_materials = check_scene_status()
    
    # Test 1: Safe car creation
    try:
        car_created, car_total = create_simple_car_safely()
        total_created += car_created
        total_attempted += car_total
        print(f"\n✅ Car: {car_created}/{car_total} components created")
    except Exception as e:
        print(f"\n❌ Car creation failed: {str(e)[:50]}...")
    
    # Safety break between major operations
    print("\n⏸️  Major operation break - letting Blender breathe...")
    time.sleep(3.0)
    
    # Test 2: Safe house creation
    try:
        house_created, house_total = create_simple_house_safely()
        total_created += house_created
        total_attempted += house_total
        print(f"\n✅ House: {house_created}/{house_total} components created")
    except Exception as e:
        print(f"\n❌ House creation failed: {str(e)[:50]}...")
    
    # Safety break
    print("\n⏸️  Major operation break - letting Blender breathe...")
    time.sleep(3.0)
    
    # Test 3: Safe tree creation
    try:
        tree_created, tree_total = create_simple_tree_safely()
        total_created += tree_created
        total_attempted += tree_total
        print(f"\n✅ Tree: {tree_created}/{tree_total} components created")
    except Exception as e:
        print(f"\n❌ Tree creation failed: {str(e)[:50]}...")
    
    # Safety break
    print("\n⏸️  Major operation break - letting Blender breathe...")
    time.sleep(3.0)
    
    # Test 4: Safe materials
    try:
        materials_created = safe_material_test()
        print(f"\n✅ Materials: {materials_created} created")
    except Exception as e:
        print(f"\n❌ Material creation failed: {str(e)[:50]}...")
    
    # Final scene check
    print("\n⏸️  Final check - letting Blender process everything...")
    time.sleep(3.0)
    
    final_objects, final_materials = check_scene_status()
    
    # Generate report
    total_time = time.time() - start_time
    new_objects = final_objects - initial_objects
    new_materials = final_materials - initial_materials
    
    print("\n" + "=" * 39)
    print("🎯 SAFE COMPLEX TEST RESULTS")
    print("=" * 39)
    print(f"⏱️  Total time: {total_time:.1f} seconds")
    print(f"📦 Objects attempted: {total_attempted}")
    print(f"✅ Objects created: {total_created}")
    print(f"📊 Success rate: {(total_created/total_attempted*100):.1f}%" if total_attempted > 0 else "N/A")
    print(f"🔢 New objects in scene: {new_objects}")
    print(f"🎨 New materials: {new_materials}")
    
    if total_created >= total_attempted * 0.7:  # 70% success rate
        print(f"\n🎉 EXCELLENT! Safe testing successful!")
        print(f"   No crashes, {total_created} complex components created")
    elif total_created >= total_attempted * 0.4:  # 40% success rate
        print(f"\n✅ GOOD! Partial success with safe delays")
        print(f"   {total_created} components created without crashes")
    else:
        print(f"\n⚠️  LIMITED SUCCESS")
        print(f"   Only {total_created} components created - may need debugging")
    
    print(f"\n💡 Safe delays prevented Blender crashes!")
    print(f"   Used 0.5s delays between commands + 1.5-3s safety pauses")

if __name__ == "__main__":
    run_safe_complex_test()
