#!/usr/bin/env python3
"""
Test script for enhanced Blender MCP object generation
Tests complex objects with the new enhanced capabilities
"""

import socket
import json
import time

def send_blender_command(command, params, port=9876, timeout=30):
    """Send command to Blender MCP server and return response"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(('localhost', port))
        
        message = {
            "command": command,
            "params": params
        }
        
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(4096).decode('utf-8')
        sock.close()
        
        return json.loads(response)
    except Exception as e:
        return {"error": str(e), "executed": False}

def test_intelligent_tree_creation():
    """Test intelligent tree creation with different types"""
    print("\n=== Testing Intelligent Tree Creation ===")
    
    tree_tests = [
        {
            "name": "Oak Tree with Geometry Nodes",
            "params": {
                "type": "oak",
                "location": [0, 0, 0],
                "height": 8.0,
                "use_geometry_nodes": True,
                "auto_material": True,
                "complexity": "high"
            }
        },
        {
            "name": "Pine Tree Forest",
            "params": {
                "type": "pine",
                "location": [5, 0, 0],
                "height": 12.0,
                "use_geometry_nodes": True,
                "auto_material": True,
                "complexity": "medium"
            }
        },
        {
            "name": "Palm Tree",
            "params": {
                "type": "palm",
                "location": [10, 0, 0],
                "height": 6.0,
                "use_geometry_nodes": True,
                "auto_material": True,
                "complexity": "high"
            }
        }
    ]
    
    for test in tree_tests:
        print(f"\nTesting: {test['name']}")
        result = send_blender_command("create_intelligent_object", test["params"])
        print(f"Result: {result}")
        time.sleep(2)  # Give Blender time to process

def test_intelligent_building_creation():
    """Test intelligent building creation"""
    print("\n=== Testing Intelligent Building Creation ===")
    
    building_tests = [
        {
            "name": "Modern House",
            "params": {
                "type": "building",
                "subtype": "house",
                "location": [0, 10, 0],
                "floors": 2,
                "width": 10.0,
                "depth": 8.0,
                "height_per_floor": 3.5,
                "auto_material": True,
                "style": "modern"
            }
        },
        {
            "name": "Office Building",
            "params": {
                "type": "building",
                "subtype": "office",
                "location": [15, 10, 0],
                "floors": 5,
                "width": 12.0,
                "depth": 15.0,
                "height_per_floor": 3.0,
                "auto_material": True,
                "style": "commercial"
            }
        },
        {
            "name": "Castle Tower",
            "params": {
                "type": "building",
                "subtype": "castle",
                "location": [30, 10, 0],
                "floors": 4,
                "width": 6.0,
                "depth": 6.0,
                "height_per_floor": 4.0,
                "auto_material": True,
                "style": "medieval"
            }
        }
    ]
    
    for test in building_tests:
        print(f"\nTesting: {test['name']}")
        result = send_blender_command("create_intelligent_object", test["params"])
        print(f"Result: {result}")
        time.sleep(2)

def test_procedural_materials():
    """Test advanced procedural material creation"""
    print("\n=== Testing Procedural Materials ===")
    
    material_tests = [
        {
            "name": "Brushed Metal",
            "params": {
                "type": "metal",
                "name": "BrushedSteel",
                "metallic": 1.0,
                "roughness": 0.2,
                "surface_variation": True
            }
        },
        {
            "name": "Clear Glass",
            "params": {
                "type": "glass",
                "name": "ClearGlass",
                "transmission": 1.0,
                "ior": 1.45,
                "roughness": 0.0
            }
        },
        {
            "name": "Oak Wood",
            "params": {
                "type": "wood",
                "name": "OakWood",
                "wood_type": "oak",
                "grain_scale": 5.0,
                "color_variation": True
            }
        },
        {
            "name": "Granite Stone",
            "params": {
                "type": "stone",
                "name": "Granite",
                "stone_type": "granite",
                "roughness": 0.8,
                "pattern_scale": 8.0
            }
        }
    ]
    
    for test in material_tests:
        print(f"\nTesting: {test['name']}")
        result = send_blender_command("create_procedural_material", test["params"])
        print(f"Result: {result}")
        time.sleep(1)

def test_complete_scene_creation():
    """Test complete scene creation with multiple elements"""
    print("\n=== Testing Complete Scene Creation ===")
    
    scene_tests = [
        {
            "name": "Interior Living Room",
            "params": {
                "type": "interior",
                "scene_type": "living_room",
                "lighting": "three_point",
                "render_engine": "EEVEE",
                "auto_populate": True,
                "quality": "medium"
            }
        },
        {
            "name": "Exterior Garden",
            "params": {
                "type": "exterior",
                "scene_type": "garden",
                "lighting": "natural",
                "render_engine": "CYCLES",
                "terrain": True,
                "vegetation": True,
                "quality": "high"
            }
        },
        {
            "name": "Studio Setup",
            "params": {
                "type": "studio",
                "scene_type": "product_shot",
                "lighting": "studio",
                "render_engine": "CYCLES",
                "background": "white_studio",
                "quality": "ultra"
            }
        }
    ]
    
    for test in scene_tests:
        print(f"\nTesting: {test['name']}")
        result = send_blender_command("create_complete_scene", test["params"])
        print(f"Result: {result}")
        time.sleep(3)

def test_geometry_networks():
    """Test Geometry Nodes network creation"""
    print("\n=== Testing Geometry Networks ===")
    
    geometry_tests = [
        {
            "name": "Array Network",
            "params": {
                "type": "array",
                "array_count": 10,
                "offset": [2.0, 0, 0],
                "variation": True
            }
        },
        {
            "name": "Scatter Network",
            "params": {
                "type": "scatter",
                "density": 50,
                "scale_variation": True,
                "rotation_variation": True
            }
        },
        {
            "name": "Deformation Network",
            "params": {
                "type": "deform",
                "deformation_type": "wave",
                "amplitude": 1.0,
                "frequency": 2.0
            }
        }
    ]
    
    for test in geometry_tests:
        print(f"\nTesting: {test['name']}")
        result = send_blender_command("create_geometry_network", test["params"])
        print(f"Result: {result}")
        time.sleep(2)

def test_lighting_environments():
    """Test professional lighting setups"""
    print("\n=== Testing Lighting Environments ===")
    
    lighting_tests = [
        {
            "name": "Three-Point Lighting",
            "params": {
                "type": "three_point",
                "target_location": [0, 0, 1],
                "intensity": 15.0,
                "color_temperature": 5500
            }
        },
        {
            "name": "Studio Lighting",
            "params": {
                "type": "studio",
                "setup": "product",
                "softbox_count": 4,
                "intensity": 20.0
            }
        },
        {
            "name": "Natural Lighting",
            "params": {
                "type": "natural",
                "sun_angle": 45,
                "sky_type": "clear",
                "atmosphere": True
            }
        }
    ]
    
    for test in lighting_tests:
        print(f"\nTesting: {test['name']}")
        result = send_blender_command("setup_lighting_environment", test["params"])
        print(f"Result: {result}")
        time.sleep(2)

def test_physics_simulations():
    """Test physics simulation setup"""
    print("\n=== Testing Physics Simulations ===")
    
    physics_tests = [
        {
            "name": "Rigid Body Tower",
            "params": {
                "type": "rigid_body",
                "objects": ["Cube", "Cube.001", "Cube.002"],
                "gravity": -9.81,
                "collision_margin": 0.04
            }
        },
        {
            "name": "Cloth Simulation",
            "params": {
                "type": "cloth",
                "target_object": "Plane",
                "quality": 5,
                "mass": 0.3,
                "pin_group": "pin_group"
            }
        },
        {
            "name": "Particle System",
            "params": {
                "type": "particles",
                "emitter": "Cube",
                "count": 1000,
                "lifetime": 50,
                "physics_type": "newton"
            }
        }
    ]
    
    for test in physics_tests:
        print(f"\nTesting: {test['name']}")
        result = send_blender_command("setup_physics_simulation", test["params"])
        print(f"Result: {result}")
        time.sleep(2)

def test_scene_analysis():
    """Test scene analysis capabilities"""
    print("\n=== Testing Scene Analysis ===")
    
    print("\nAnalyzing current scene...")
    result = send_blender_command("analyze_scene", {
        "type": "comprehensive",
        "include_performance": True,
        "include_recommendations": True
    })
    print(f"Analysis Result: {result}")
    
    print("\nGetting scene information...")
    result = send_blender_command("get_scene_info", {})
    print(f"Scene Info: {result}")

def run_comprehensive_test():
    """Run comprehensive test of all enhanced features"""
    print("🚀 Starting Comprehensive Enhanced Blender MCP Test")
    print("=" * 60)
    
    try:
        # Test intelligent object creation
        test_intelligent_tree_creation()
        test_intelligent_building_creation()
        
        # Test advanced materials
        test_procedural_materials()
        
        # Test complete scenes
        test_complete_scene_creation()
        
        # Test Geometry Nodes
        test_geometry_networks()
        
        # Test lighting systems
        test_lighting_environments()
        
        # Test physics simulations
        test_physics_simulations()
        
        # Test scene analysis
        test_scene_analysis()
        
        print("\n" + "=" * 60)
        print("🎉 Comprehensive test completed!")
        print("Check Blender to see the generated objects and scenes.")
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")

if __name__ == "__main__":
    run_comprehensive_test()
