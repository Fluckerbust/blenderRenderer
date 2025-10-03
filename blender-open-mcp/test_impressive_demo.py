#!/usr/bin/env python3
"""
Test complex object creation with fixed context issues
Let's try to create some impressive complex scenes
"""

import socket
import json
import time

def send_blender_command(command, params, port=9876, timeout=20):
    """Send command to Blender MCP server and return response"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(('localhost', port))
        
        message = {
            "command": command,
            "params": params
        }
        
        print(f"🔧 {command}: {params.get('type', '')} {params.get('name', '')}")
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(8192).decode('utf-8')
        sock.close()
        
        result = json.loads(response)
        return result
    except Exception as e:
        return {"error": str(e), "executed": False}

def test_basic_object_creation():
    """Test basic object creation after context fixes"""
    print("🧱 Testing Basic Object Creation")
    print("=" * 32)
    
    objects_to_create = [
        {"type": "cube", "location": [0, 0, 0], "name": "Platform_Base"},
        {"type": "sphere", "location": [3, 0, 1], "name": "Floating_Orb"},
        {"type": "cylinder", "location": [6, 0, 0], "name": "Pillar_Column"},
        {"type": "cone", "location": [9, 0, 0], "name": "Traffic_Cone"},
        {"type": "torus", "location": [12, 0, 1], "name": "Ring_Portal"}
    ]
    
    created_objects = []
    for obj_data in objects_to_create:
        result = send_blender_command("create_object", obj_data)
        
        if result.get("executed"):
            created_objects.append(obj_data["name"])
            print(f"✅ {obj_data['name']}")
            if result.get("enhanced_features"):
                print(f"   Features: {', '.join(result['enhanced_features'])}")
        else:
            print(f"❌ {obj_data['name']}: {result.get('error', '')[:50]}...")
        
        time.sleep(1)
    
    return created_objects

def test_intelligent_tree_creation():
    """Test intelligent tree creation"""
    print("\n🌳 Testing Intelligent Tree Creation")
    print("=" * 35)
    
    trees_to_create = [
        {
            "type": "oak",
            "location": [0, 10, 0],
            "height": 8.0,
            "name": "Ancient_Oak",
            "auto_material": True,
            "use_geometry_nodes": True
        },
        {
            "type": "pine", 
            "location": [5, 10, 0],
            "height": 12.0,
            "name": "Tall_Pine",
            "auto_material": True,
            "complexity": "high"
        },
        {
            "type": "palm",
            "location": [10, 10, 0], 
            "height": 6.0,
            "name": "Tropical_Palm",
            "auto_material": True
        }
    ]
    
    created_trees = []
    for tree_data in trees_to_create:
        result = send_blender_command("create_intelligent_object", tree_data)
        
        if result.get("executed"):
            created_trees.append(tree_data["name"])
            print(f"✅ {tree_data['name']}")
            if result.get("objects"):
                print(f"   Components: {', '.join(result['objects'])}")
        else:
            print(f"❌ {tree_data['name']}: {result.get('error', '')[:50]}...")
        
        time.sleep(2)
    
    return created_trees

def test_building_creation():
    """Test intelligent building creation"""
    print("\n🏠 Testing Intelligent Building Creation")
    print("=" * 38)
    
    buildings_to_create = [
        {
            "type": "building",
            "subtype": "house",
            "location": [0, 20, 0],
            "floors": 2,
            "width": 10.0,
            "depth": 8.0,
            "name": "Modern_House",
            "style": "modern"
        },
        {
            "type": "building",
            "subtype": "tower",
            "location": [15, 20, 0],
            "floors": 5,
            "width": 6.0, 
            "depth": 6.0,
            "name": "Watch_Tower",
            "style": "medieval"
        },
        {
            "type": "building",
            "subtype": "warehouse",
            "location": [30, 20, 0],
            "floors": 1,
            "width": 20.0,
            "depth": 15.0,
            "name": "Industrial_Warehouse",
            "style": "industrial"
        }
    ]
    
    created_buildings = []
    for building_data in buildings_to_create:
        result = send_blender_command("create_intelligent_object", building_data)
        
        if result.get("executed"):
            created_buildings.append(building_data["name"])
            print(f"✅ {building_data['name']}")
            if result.get("objects"):
                print(f"   Components: {len(result['objects'])} elements")
        else:
            print(f"❌ {building_data['name']}: {result.get('error', '')[:50]}...")
        
        time.sleep(2)
    
    return created_buildings

def test_complete_scene_creation():
    """Test complete scene creation"""
    print("\n🌅 Testing Complete Scene Creation")
    print("=" * 34)
    
    scenes_to_create = [
        {
            "type": "exterior",
            "scene_type": "park",
            "lighting": "natural",
            "render_engine": "EEVEE",
            "name": "City_Park_Scene"
        },
        {
            "type": "studio",
            "scene_type": "product_shot", 
            "lighting": "studio",
            "render_engine": "CYCLES",
            "name": "Product_Studio_Scene"
        }
    ]
    
    created_scenes = []
    for scene_data in scenes_to_create:
        result = send_blender_command("create_complete_scene", scene_data)
        
        if result.get("executed"):
            created_scenes.append(scene_data["name"])
            print(f"✅ {scene_data['name']}")
        else:
            print(f"❌ {scene_data['name']}: {result.get('error', '')[:50]}...")
        
        time.sleep(3)
    
    return created_scenes

def test_advanced_material_assignment():
    """Test applying materials to created objects"""
    print("\n🎨 Testing Advanced Material Assignment")
    print("=" * 40)
    
    # Get current objects
    result = send_blender_command("get_scene_info", {})
    if not result.get("executed"):
        print("❌ Cannot get scene info")
        return []
    
    objects = result.get("scene_info", {}).get("objects", [])
    print(f"Found {len(objects)} objects in scene")
    
    # Try to assign materials to some objects
    material_assignments = [
        {"target": "Platform_Base", "material_type": "metal"},
        {"target": "Floating_Orb", "material_type": "glass"},
        {"target": "Modern_House", "material_type": "stone"}
    ]
    
    assigned_materials = []
    for assignment in material_assignments:
        if assignment["target"] in objects:
            result = send_blender_command("create_procedural_material", {
                "type": assignment["material_type"],
                "name": f"{assignment['target']}_Material",
                "target_object": assignment["target"]
            })
            
            if result.get("executed"):
                assigned_materials.append(assignment["target"])
                print(f"✅ {assignment['target']} → {assignment['material_type']}")
            else:
                print(f"❌ {assignment['target']}: {result.get('error', '')[:50]}...")
        else:
            print(f"⏭️  {assignment['target']}: Object not found")
        
        time.sleep(1)
    
    return assigned_materials

def create_impressive_complex_scene():
    """Create an impressive complex scene step by step"""
    print("🎬 Creating Impressive Complex Scene")
    print("=" * 37)
    
    scene_report = {
        "basic_objects": 0,
        "trees": 0,
        "buildings": 0,
        "scenes": 0,
        "materials": 0,
        "total_time": 0
    }
    
    start_time = time.time()
    
    # Step 1: Basic objects
    print("\n📦 Step 1: Creating basic geometric objects...")
    basic_objects = test_basic_object_creation()
    scene_report["basic_objects"] = len(basic_objects)
    
    # Step 2: Trees
    print("\n🌳 Step 2: Creating intelligent trees...")
    trees = test_intelligent_tree_creation()
    scene_report["trees"] = len(trees)
    
    # Step 3: Buildings
    print("\n🏠 Step 3: Creating intelligent buildings...")
    buildings = test_building_creation()
    scene_report["buildings"] = len(buildings)
    
    # Step 4: Complete scenes
    print("\n🌅 Step 4: Creating complete scenes...")
    scenes = test_complete_scene_creation()
    scene_report["scenes"] = len(scenes)
    
    # Step 5: Materials
    print("\n🎨 Step 5: Applying advanced materials...")
    materials = test_advanced_material_assignment()
    scene_report["materials"] = len(materials)
    
    scene_report["total_time"] = time.time() - start_time
    
    return scene_report

def generate_final_scene_report():
    """Generate final comprehensive scene report"""
    print("\n📊 Final Scene Analysis")
    print("=" * 25)
    
    result = send_blender_command("analyze_scene", {
        "type": "comprehensive",
        "include_performance": True
    })
    
    if result.get("executed"):
        analysis = result.get("analysis", {})
        return analysis
    
    return None

def run_impressive_demo():
    """Run the impressive complex object creation demo"""
    print("🚀 IMPRESSIVE COMPLEX OBJECT CREATION DEMO")
    print("=" * 44)
    
    # Create the complex scene
    scene_report = create_impressive_complex_scene()
    
    # Get final analysis
    final_analysis = generate_final_scene_report()
    
    # Generate comprehensive report
    print("\n" + "=" * 44)
    print("🎯 COMPLEX SCENE CREATION REPORT")
    print("=" * 44)
    
    print(f"⏱️  Total creation time: {scene_report['total_time']:.1f} seconds")
    print(f"📦 Basic objects created: {scene_report['basic_objects']}")
    print(f"🌳 Intelligent trees created: {scene_report['trees']}")
    print(f"🏠 Buildings created: {scene_report['buildings']}")
    print(f"🌅 Complete scenes created: {scene_report['scenes']}")
    print(f"🎨 Materials applied: {scene_report['materials']}")
    
    if final_analysis:
        print(f"\n📊 Final Scene Statistics:")
        print(f"   Total objects: {final_analysis.get('object_count', 0)}")
        print(f"   Total materials: {final_analysis.get('material_count', 0)}")
        print(f"   Lights: {final_analysis.get('light_count', 0)}")
        print(f"   Cameras: {final_analysis.get('camera_count', 0)}")
    
    total_created = sum([
        scene_report['basic_objects'],
        scene_report['trees'],
        scene_report['buildings'],
        scene_report['scenes'],
        scene_report['materials']
    ])
    
    if total_created >= 5:
        print(f"\n🎉 IMPRESSIVE DEMO SUCCESS!")
        print(f"   Created {total_created} complex elements")
        print(f"   Enhanced Blender MCP system working excellently!")
    elif total_created >= 2:
        print(f"\n✅ PARTIAL SUCCESS")
        print(f"   Created {total_created} elements - some features working")
    else:
        print(f"\n⚠️  NEEDS DEBUGGING")
        print(f"   Only {total_created} elements created - context issues remain")

if __name__ == "__main__":
    run_impressive_demo()
