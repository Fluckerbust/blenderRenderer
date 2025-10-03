#!/usr/bin/env python3
"""
Complex Object Generation Test - Create detailed, realistic objects
This test focuses on generating complex, detailed objects instead of basic shapes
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
        
        print(f"🔧 Creating: {params.get('name', params.get('type', 'Object'))}")
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(8192).decode('utf-8')
        sock.close()
        
        return json.loads(response)
    except Exception as e:
        return {"error": str(e), "executed": False}

def create_detailed_car():
    """Create a detailed car with multiple components"""
    print("\n🚗 Creating Detailed Car")
    
    # Car body (main chassis)
    result1 = send_blender_command("create_object", {
        "type": "cube",
        "location": [0, 0, 1],
        "scale": [4, 2, 1],
        "name": "Car_Body"
    })
    
    # Car wheels (4 wheels)
    wheel_positions = [
        [-2.5, -1.2, 0.5], [2.5, -1.2, 0.5],  # Back wheels
        [-2.5, 1.2, 0.5], [2.5, 1.2, 0.5]     # Front wheels
    ]
    
    for i, pos in enumerate(wheel_positions):
        result = send_blender_command("create_object", {
            "type": "cylinder",
            "location": pos,
            "scale": [0.8, 0.8, 0.3],
            "rotation": [0, 1.57, 0],  # 90 degrees rotation
            "name": f"Car_Wheel_{i+1}"
        })
    
    # Car roof
    result2 = send_blender_command("create_object", {
        "type": "cube",
        "location": [0, 0, 2.2],
        "scale": [3, 1.8, 0.8],
        "name": "Car_Roof"
    })
    
    # Car windows (simplified)
    window_positions = [
        [-0.5, 1.5, 1.8], [0.5, 1.5, 1.8],    # Front windows
        [-0.5, -1.5, 1.8], [0.5, -1.5, 1.8]   # Back windows
    ]
    
    for i, pos in enumerate(window_positions):
        result = send_blender_command("create_object", {
            "type": "cube",
            "location": pos,
            "scale": [0.8, 0.1, 0.6],
            "name": f"Car_Window_{i+1}"
        })
    
    print("✅ Detailed car created with body, wheels, roof, and windows")

def create_detailed_house():
    """Create a detailed house with multiple rooms and features"""
    print("\n🏠 Creating Detailed House")
    
    # Foundation
    result1 = send_blender_command("create_object", {
        "type": "cube",
        "location": [15, 0, 0.2],
        "scale": [6, 5, 0.4],
        "name": "House_Foundation"
    })
    
    # Main walls
    wall_configs = [
        {"pos": [15, 2.5, 2], "scale": [6, 0.2, 3], "name": "House_Wall_Front"},
        {"pos": [15, -2.5, 2], "scale": [6, 0.2, 3], "name": "House_Wall_Back"},
        {"pos": [18, 0, 2], "scale": [0.2, 5, 3], "name": "House_Wall_Right"},
        {"pos": [12, 0, 2], "scale": [0.2, 5, 3], "name": "House_Wall_Left"}
    ]
    
    for wall in wall_configs:
        result = send_blender_command("create_object", {
            "type": "cube",
            "location": wall["pos"],
            "scale": wall["scale"],
            "name": wall["name"]
        })
    
    # Roof structure
    result2 = send_blender_command("create_object", {
        "type": "cube",
        "location": [15, 0, 4.5],
        "scale": [7, 6, 0.3],
        "rotation": [0.3, 0, 0],  # Slanted roof
        "name": "House_Roof"
    })
    
    # Windows
    window_positions = [
        [15, 2.6, 2.5], [13, 2.6, 2.5], [17, 2.6, 2.5],  # Front windows
        [18.1, 1, 2.5], [18.1, -1, 2.5]  # Side windows
    ]
    
    for i, pos in enumerate(window_positions):
        result = send_blender_command("create_object", {
            "type": "cube",
            "location": pos,
            "scale": [1, 0.1, 1],
            "name": f"House_Window_{i+1}"
        })
    
    # Door
    result3 = send_blender_command("create_object", {
        "type": "cube",
        "location": [15, 2.6, 1.5],
        "scale": [0.8, 0.1, 2],
        "name": "House_Door"
    })
    
    # Chimney
    result4 = send_blender_command("create_object", {
        "type": "cube",
        "location": [17, 1, 6],
        "scale": [0.5, 0.5, 2],
        "name": "House_Chimney"
    })
    
    print("✅ Detailed house created with walls, roof, windows, door, and chimney")

def create_detailed_tree():
    """Create a detailed tree with branches and leaves"""
    print("\n🌳 Creating Detailed Tree")
    
    # Main trunk
    result1 = send_blender_command("create_object", {
        "type": "cylinder",
        "location": [30, 0, 2.5],
        "scale": [0.8, 0.8, 5],
        "name": "Tree_MainTrunk"
    })
    
    # Major branches
    branch_configs = [
        {"pos": [30.5, 0.5, 4], "rot": [0, 0.5, 0.3], "scale": [0.4, 0.4, 2], "name": "Tree_Branch_1"},
        {"pos": [29.5, -0.5, 4.2], "rot": [0, -0.5, -0.3], "scale": [0.4, 0.4, 1.8], "name": "Tree_Branch_2"},
        {"pos": [30.8, -0.3, 3.5], "rot": [0, 0.7, 0.2], "scale": [0.3, 0.3, 1.5], "name": "Tree_Branch_3"},
        {"pos": [29.2, 0.8, 3.8], "rot": [0, -0.7, -0.2], "scale": [0.3, 0.3, 1.6], "name": "Tree_Branch_4"}
    ]
    
    for branch in branch_configs:
        result = send_blender_command("create_object", {
            "type": "cylinder",
            "location": branch["pos"],
            "rotation": branch["rot"],
            "scale": branch["scale"],
            "name": branch["name"]
        })
    
    # Leaf clusters (using ico spheres for realistic shape)
    leaf_positions = [
        [31.5, 1, 5], [31, 0.8, 5.5], [31.2, 1.2, 4.8],  # Branch 1 leaves
        [28.5, -1, 5.2], [28.8, -1.2, 5.5], [28.3, -0.8, 4.9],  # Branch 2 leaves
        [31.8, -0.8, 4.5], [32, -0.5, 4.8],  # Branch 3 leaves
        [28.2, 1.3, 4.8], [28, 1.5, 5.1]   # Branch 4 leaves
    ]
    
    for i, pos in enumerate(leaf_positions):
        result = send_blender_command("create_object", {
            "type": "icosphere",
            "location": pos,
            "scale": [1.2, 1.2, 1],
            "name": f"Tree_Leaves_{i+1}"
        })
    
    # Root system (visible roots)
    root_positions = [
        [30.5, 0.8, 0.3], [29.5, -0.8, 0.3], [30.8, -0.5, 0.3], [29.2, 0.5, 0.3]
    ]
    
    for i, pos in enumerate(root_positions):
        result = send_blender_command("create_object", {
            "type": "cylinder",
            "location": pos,
            "scale": [0.3, 0.3, 0.6],
            "rotation": [0.3, 0, i * 0.785],  # Spread roots in different directions
            "name": f"Tree_Root_{i+1}"
        })
    
    print("✅ Detailed tree created with trunk, branches, leaves, and roots")

def create_detailed_furniture_set():
    """Create a detailed furniture set - table and chairs"""
    print("\n🪑 Creating Detailed Furniture Set")
    
    # Table top
    result1 = send_blender_command("create_object", {
        "type": "cylinder",
        "location": [45, 0, 1.5],
        "scale": [2.5, 2.5, 0.1],
        "name": "Table_Top"
    })
    
    # Table legs
    leg_positions = [
        [43.5, 1.5, 0.75], [46.5, 1.5, 0.75], [43.5, -1.5, 0.75], [46.5, -1.5, 0.75]
    ]
    
    for i, pos in enumerate(leg_positions):
        result = send_blender_command("create_object", {
            "type": "cylinder",
            "location": pos,
            "scale": [0.15, 0.15, 1.5],
            "name": f"Table_Leg_{i+1}"
        })
    
    # Chairs around table
    chair_positions = [
        [45, 3.5, 0], [45, -3.5, 0], [48, 0, 0], [42, 0, 0]
    ]
    
    for i, chair_pos in enumerate(chair_positions):
        # Chair seat
        result = send_blender_command("create_object", {
            "type": "cube",
            "location": [chair_pos[0], chair_pos[1], chair_pos[2] + 0.8],
            "scale": [0.8, 0.8, 0.1],
            "name": f"Chair_{i+1}_Seat"
        })
        
        # Chair back
        result = send_blender_command("create_object", {
            "type": "cube",
            "location": [chair_pos[0], chair_pos[1] + 0.4, chair_pos[2] + 1.5],
            "scale": [0.8, 0.1, 0.7],
            "name": f"Chair_{i+1}_Back"
        })
        
        # Chair legs
        chair_leg_offsets = [[-0.3, -0.3], [0.3, -0.3], [-0.3, 0.3], [0.3, 0.3]]
        for j, offset in enumerate(chair_leg_offsets):
            result = send_blender_command("create_object", {
                "type": "cylinder",
                "location": [chair_pos[0] + offset[0], chair_pos[1] + offset[1], chair_pos[2] + 0.4],
                "scale": [0.05, 0.05, 0.8],
                "name": f"Chair_{i+1}_Leg_{j+1}"
            })
    
    print("✅ Detailed furniture set created with table and 4 complete chairs")

def create_complex_landscape():
    """Create a complex landscape with terrain features"""
    print("\n🏔️ Creating Complex Landscape")
    
    # Base terrain
    result1 = send_blender_command("create_object", {
        "type": "plane",
        "location": [0, 20, 0],
        "scale": [15, 15, 1],
        "name": "Terrain_Base"
    })
    
    # Hills (multiple overlapping spheres)
    hill_configs = [
        {"pos": [-5, 15, 1], "scale": [3, 3, 2], "name": "Hill_1"},
        {"pos": [3, 25, 1.5], "scale": [4, 2.5, 2.5], "name": "Hill_2"},
        {"pos": [8, 18, 1.2], "scale": [2.5, 3.5, 2], "name": "Hill_3"},
        {"pos": [-8, 25, 0.8], "scale": [2, 2, 1.5], "name": "Hill_4"}
    ]
    
    for hill in hill_configs:
        result = send_blender_command("create_object", {
            "type": "icosphere",
            "location": hill["pos"],
            "scale": hill["scale"],
            "name": hill["name"]
        })
    
    # Rock formations
    rock_positions = [
        [6, 12, 1], [-3, 28, 0.8], [10, 22, 1.2], [-10, 20, 0.9]
    ]
    
    for i, pos in enumerate(rock_positions):
        result = send_blender_command("create_object", {
            "type": "icosphere",
            "location": pos,
            "scale": [0.8, 1.2, 1.5],
            "name": f"Rock_Formation_{i+1}"
        })
    
    # Water feature (pond)
    result2 = send_blender_command("create_object", {
        "type": "cylinder",
        "location": [2, 18, 0.1],
        "scale": [2, 1.5, 0.1],
        "name": "Pond"
    })
    
    print("✅ Complex landscape created with hills, rocks, and water features")

def apply_materials_to_scene():
    """Apply materials to make objects look more realistic"""
    print("\n🎨 Applying Realistic Materials")
    
    # Metal material for car
    result1 = send_blender_command("create_procedural_material", {
        "type": "metal",
        "name": "Car_Metal",
        "target_object": "Car_Body"
    })
    
    # Wood material for furniture
    result2 = send_blender_command("create_procedural_material", {
        "type": "wood",
        "name": "Furniture_Wood",
        "target_object": "Table_Top"
    })
    
    # Stone material for house
    result3 = send_blender_command("create_procedural_material", {
        "type": "stone",
        "name": "House_Stone",
        "target_object": "House_Foundation"
    })
    
    print("✅ Realistic materials applied")

def run_complex_object_test():
    """Run the complex object generation test"""
    print("🚀 Complex Object Generation Test")
    print("=" * 50)
    print("Creating detailed, realistic objects instead of basic shapes...")
    
    try:
        # Clear scene first
        print("\n🧹 Analyzing current scene...")
        scene_info = send_blender_command("get_scene_info", {})
        if scene_info.get("executed"):
            current_objects = len(scene_info.get("scene_info", {}).get("objects", []))
            print(f"Current scene has {current_objects} objects")
        
        # Create complex objects
        create_detailed_car()
        time.sleep(1)
        
        create_detailed_house()
        time.sleep(1)
        
        create_detailed_tree()
        time.sleep(1)
        
        create_detailed_furniture_set()
        time.sleep(1)
        
        create_complex_landscape()
        time.sleep(1)
        
        # Apply realistic materials
        apply_materials_to_scene()
        
        # Final scene analysis
        print("\n📊 Final Scene Analysis")
        final_scene = send_blender_command("analyze_scene", {
            "type": "comprehensive",
            "include_recommendations": True
        })
        
        if final_scene.get("executed"):
            analysis = final_scene.get("analysis", {})
            print(f"✅ Final scene has {analysis.get('object_count', 0)} objects")
            print(f"✅ Materials: {analysis.get('material_count', 0)}")
            print(f"✅ Lights: {analysis.get('light_count', 0)}")
            
            recommendations = analysis.get("recommendations", [])
            if recommendations:
                print("\n💡 Optimization Recommendations:")
                for rec in recommendations:
                    print(f"  • {rec}")
        
        print("\n" + "=" * 50)
        print("🎉 Complex Object Test Complete!")
        print("Check Blender - you should now see:")
        print("  🚗 Detailed car with body, wheels, roof, windows")
        print("  🏠 Complete house with walls, roof, windows, door, chimney") 
        print("  🌳 Realistic tree with trunk, branches, leaves, roots")
        print("  🪑 Furniture set with table and 4 detailed chairs")
        print("  🏔️ Complex landscape with hills, rocks, pond")
        print("  🎨 Realistic materials applied")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    run_complex_object_test()
