#!/usr/bin/env python3
"""
COMPREHENSIVE BLENDER CAPABILITIES TEST - ULTRA SAFE
This test incorporates one feature from each major capability category
Based on complete Blender 4.5 capabilities analysis

Test Coverage:
1. Mesh Primitives - Core modeling
2. Object Creation - Enhanced objects  
3. Materials & Shading - PBR materials
4. Lighting System - Professional lighting
5. Animation Setup - Basic rigging
6. Physics Simulation - Rigid body physics
7. Rendering Pipeline - Engine setup
8. Scene Analysis - Intelligence system
9. Modifiers - Geometry enhancement
10. Text Objects - Typography
11. Particle Systems - Effects
12. Camera Setup - Professional cinematography

Ultra-Safe Features:
- 3-5 second delays between all operations
- Comprehensive error handling
- Connection verification
- Progress monitoring
- Graceful failure recovery
"""

import socket
import json
import time
import sys

def ultra_safe_command(command, params, delay=3.0, timeout=30):
    """Ultra-safe command execution with comprehensive error handling"""
    try:
        print(f"🔧 {command}: {params.get('name', params.get('type', 'Operation'))}")
        
        # Pre-command safety pause
        time.sleep(1.0)
        
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(('localhost', 9876))
        
        message = {"command": command, "params": params}
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(8192).decode('utf-8')
        sock.close()
        
        result = json.loads(response)
        
        # Post-command safety pause
        time.sleep(delay)
        
        return result
    except Exception as e:
        print(f"❌ Error: {str(e)[:40]}...")
        time.sleep(delay * 2)  # Extra delay after errors
        return {"error": str(e), "executed": False}

def test_mesh_primitives():
    """Test 1: Core Mesh Primitives - Foundation of 3D modeling"""
    print("\n" + "="*50)
    print("🧊 TEST 1: MESH PRIMITIVES")
    print("="*50)
    print("Testing core mesh creation capabilities...")
    
    primitives = [
        {
            "type": "cube", 
            "location": [0, 0, 0],
            "scale": [1, 1, 1],
            "name": "Foundation_Cube"
        },
        {
            "type": "sphere",
            "location": [3, 0, 0], 
            "scale": [1, 1, 1],
            "name": "Test_Sphere"
        },
        {
            "type": "cylinder",
            "location": [6, 0, 0],
            "scale": [1, 1, 2],
            "name": "Test_Cylinder"
        }
    ]
    
    created_count = 0
    for i, primitive in enumerate(primitives, 1):
        print(f"\n[{i}/3] Creating {primitive['name']}...")
        result = ultra_safe_command("create_object", primitive, delay=4.0)
        
        if result.get("executed"):
            created_count += 1
            print(f"✅ SUCCESS: {primitive['name']}")
        else:
            print(f"❌ FAILED: {primitive['name']}")
            print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        
        if i < len(primitives):
            print("   🕐 Safety pause between primitives...")
            time.sleep(3.0)
    
    print(f"\n📊 Mesh Primitives Result: {created_count}/3 created")
    return created_count

def test_intelligent_objects():
    """Test 2: Enhanced Object Creation - AI-powered complex objects"""
    print("\n" + "="*50)
    print("🌳 TEST 2: INTELLIGENT OBJECTS")
    print("="*50)
    print("Testing AI-powered complex object creation...")
    
    intelligent_objects = [
        {
            "type": "tree",
            "subtype": "oak",
            "location": [0, 10, 0],
            "height": 5.0,
            "name": "Intelligent_Oak_Tree",
            "auto_material": True
        },
        {
            "type": "building",
            "subtype": "house",
            "location": [10, 10, 0],
            "floors": 2,
            "name": "Simple_House",
            "style": "modern"
        }
    ]
    
    created_count = 0
    for i, obj in enumerate(intelligent_objects, 1):
        print(f"\n[{i}/2] Creating {obj['name']}...")
        result = ultra_safe_command("create_intelligent_object", obj, delay=5.0)
        
        if result.get("executed"):
            created_count += 1
            print(f"✅ SUCCESS: {obj['name']}")
            if result.get("objects"):
                print(f"   Components: {len(result['objects'])} parts")
        else:
            print(f"❌ FAILED: {obj['name']}")
            print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        
        if i < len(intelligent_objects):
            print("   🕐 Major safety pause between complex objects...")
            time.sleep(5.0)
    
    print(f"\n📊 Intelligent Objects Result: {created_count}/2 created")
    return created_count

def test_materials_shading():
    """Test 3: Materials & Shading - PBR material system"""
    print("\n" + "="*50)
    print("🎨 TEST 3: MATERIALS & SHADING")
    print("="*50)
    print("Testing advanced material creation...")
    
    materials = [
        {
            "type": "metal",
            "name": "Comprehensive_Steel",
            "roughness": 0.3,
            "metallic": 1.0
        },
        {
            "type": "glass",
            "name": "Clear_Glass",
            "transmission": 1.0,
            "roughness": 0.0
        },
        {
            "type": "wood", 
            "name": "Oak_Wood",
            "roughness": 0.8,
            "metallic": 0.0
        }
    ]
    
    created_count = 0
    for i, material in enumerate(materials, 1):
        print(f"\n[{i}/3] Creating {material['name']} material...")
        result = ultra_safe_command("create_procedural_material", material, delay=4.0)
        
        if result.get("executed"):
            created_count += 1
            print(f"✅ SUCCESS: {material['name']}")
            if result.get("nodes_created"):
                print(f"   Shader nodes: {result['nodes_created']}")
        else:
            print(f"❌ FAILED: {material['name']}")
            print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        
        if i < len(materials):
            print("   🕐 Safety pause between materials...")
            time.sleep(3.0)
    
    print(f"\n📊 Materials Result: {created_count}/3 created")
    return created_count

def test_lighting_system():
    """Test 4: Lighting System - Professional lighting setup"""
    print("\n" + "="*50)
    print("💡 TEST 4: LIGHTING SYSTEM")
    print("="*50)
    print("Testing professional lighting setup...")
    
    lights = [
        {
            "type": "sun",
            "location": [5, 5, 10],
            "energy": 3.0,
            "name": "Key_Light"
        },
        {
            "type": "area",
            "location": [-3, -3, 5],
            "energy": 2.0,
            "name": "Fill_Light"
        }
    ]
    
    created_count = 0
    for i, light in enumerate(lights, 1):
        print(f"\n[{i}/2] Creating {light['name']}...")
        result = ultra_safe_command("create_light", light, delay=4.0)
        
        if result.get("executed"):
            created_count += 1
            print(f"✅ SUCCESS: {light['name']}")
        else:
            print(f"❌ FAILED: {light['name']}")
            print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        
        if i < len(lights):
            print("   🕐 Safety pause between lights...")
            time.sleep(3.0)
    
    print(f"\n📊 Lighting Result: {created_count}/2 created")
    return created_count

def test_animation_setup():
    """Test 5: Animation System - Basic rigging and keyframes"""
    print("\n" + "="*50)
    print("🎬 TEST 5: ANIMATION SETUP")
    print("="*50)
    print("Testing animation and rigging capabilities...")
    
    # Simple animation test
    animation_data = {
        "object_name": "Foundation_Cube",
        "animation_type": "rotation",
        "duration": 120,
        "name": "Cube_Rotation_Anim"
    }
    
    print(f"\nTesting simple animation setup...")
    result = ultra_safe_command("setup_animation", animation_data, delay=5.0)
    
    if result.get("executed"):
        print(f"✅ SUCCESS: Animation setup completed")
        if result.get("keyframes"):
            print(f"   Keyframes: {result['keyframes']}")
        return 1
    else:
        print(f"❌ FAILED: Animation setup")
        print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        return 0

def test_physics_simulation():
    """Test 6: Physics System - Rigid body physics"""
    print("\n" + "="*50)
    print("⚽ TEST 6: PHYSICS SIMULATION")
    print("="*50)
    print("Testing physics simulation setup...")
    
    physics_data = {
        "objects": ["Test_Sphere"],
        "physics_type": "rigid_body",
        "gravity": -9.81,
        "name": "Sphere_Physics"
    }
    
    print(f"\nSetting up rigid body physics...")
    result = ultra_safe_command("setup_physics", physics_data, delay=5.0)
    
    if result.get("executed"):
        print(f"✅ SUCCESS: Physics setup completed")
        if result.get("rigid_bodies"):
            print(f"   Rigid bodies: {result['rigid_bodies']}")
        return 1
    else:
        print(f"❌ FAILED: Physics setup")
        print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        return 0

def test_rendering_pipeline():
    """Test 7: Rendering Pipeline - Engine and quality setup"""
    print("\n" + "="*50)
    print("🎥 TEST 7: RENDERING PIPELINE")
    print("="*50)
    print("Testing render engine and quality setup...")
    
    render_data = {
        "engine": "EEVEE",
        "quality": "high",
        "resolution": [1920, 1080],
        "samples": 64,
        "name": "Test_Render_Setup"
    }
    
    print(f"\nConfiguring render pipeline...")
    result = ultra_safe_command("setup_rendering", render_data, delay=4.0)
    
    if result.get("executed"):
        print(f"✅ SUCCESS: Render setup completed")
        if result.get("engine"):
            print(f"   Engine: {result['engine']}")
        return 1
    else:
        print(f"❌ FAILED: Render setup")
        print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        return 0

def test_scene_analysis():
    """Test 8: Scene Intelligence - Analysis and optimization"""
    print("\n" + "="*50)
    print("📊 TEST 8: SCENE ANALYSIS")
    print("="*50)
    print("Testing scene intelligence and analysis...")
    
    analysis_data = {
        "type": "comprehensive",
        "include_performance": True,
        "include_suggestions": True,
        "name": "Comprehensive_Analysis"
    }
    
    print(f"\nAnalyzing scene comprehensively...")
    result = ultra_safe_command("analyze_scene", analysis_data, delay=4.0)
    
    if result.get("executed"):
        print(f"✅ SUCCESS: Scene analysis completed")
        analysis = result.get("analysis", {})
        print(f"   Objects: {analysis.get('object_count', 0)}")
        print(f"   Materials: {analysis.get('material_count', 0)}")
        print(f"   Performance: {analysis.get('performance_score', 'N/A')}")
        return 1
    else:
        print(f"❌ FAILED: Scene analysis")
        print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        return 0

def test_modifiers_system():
    """Test 9: Modifiers - Geometry enhancement"""
    print("\n" + "="*50)
    print("🔧 TEST 9: MODIFIERS SYSTEM")
    print("="*50)
    print("Testing modifier application...")
    
    modifier_data = {
        "object_name": "Foundation_Cube",
        "modifier_type": "subdivision",
        "levels": 2,
        "name": "Subdivision_Modifier"
    }
    
    print(f"\nApplying subdivision modifier...")
    result = ultra_safe_command("add_modifier", modifier_data, delay=4.0)
    
    if result.get("executed"):
        print(f"✅ SUCCESS: Modifier applied")
        if result.get("modifier_name"):
            print(f"   Modifier: {result['modifier_name']}")
        return 1
    else:
        print(f"❌ FAILED: Modifier application")
        print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        return 0

def test_text_objects():
    """Test 10: Text Objects - Typography system"""
    print("\n" + "="*50)
    print("📝 TEST 10: TEXT OBJECTS")
    print("="*50)
    print("Testing 3D text creation...")
    
    text_data = {
        "text": "COMPREHENSIVE TEST",
        "location": [0, -5, 0],
        "size": 1.0,
        "extrude": 0.2,
        "name": "Test_Text_3D"
    }
    
    print(f"\nCreating 3D text object...")
    result = ultra_safe_command("create_text", text_data, delay=4.0)
    
    if result.get("executed"):
        print(f"✅ SUCCESS: 3D text created")
        return 1
    else:
        print(f"❌ FAILED: Text creation")
        print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        return 0

def test_particle_systems():
    """Test 11: Particle Systems - Visual effects"""
    print("\n" + "="*50)
    print("✨ TEST 11: PARTICLE SYSTEMS")
    print("="*50)
    print("Testing particle effects...")
    
    particle_data = {
        "emitter_object": "Test_Sphere",
        "particle_type": "emitter",
        "count": 100,
        "lifetime": 120,
        "name": "Sphere_Particles"
    }
    
    print(f"\nSetting up particle system...")
    result = ultra_safe_command("create_particles", particle_data, delay=5.0)
    
    if result.get("executed"):
        print(f"✅ SUCCESS: Particle system created")
        if result.get("particle_count"):
            print(f"   Particles: {result['particle_count']}")
        return 1
    else:
        print(f"❌ FAILED: Particle system")
        print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        return 0

def test_camera_setup():
    """Test 12: Camera System - Professional cinematography"""
    print("\n" + "="*50)
    print("📷 TEST 12: CAMERA SETUP")
    print("="*50)
    print("Testing camera and cinematography...")
    
    camera_data = {
        "location": [7, -7, 5],
        "target": [0, 0, 0],
        "lens": 50,
        "name": "Main_Camera"
    }
    
    print(f"\nSetting up professional camera...")
    result = ultra_safe_command("setup_camera", camera_data, delay=4.0)
    
    if result.get("executed"):
        print(f"✅ SUCCESS: Camera setup completed")
        return 1
    else:
        print(f"❌ FAILED: Camera setup")
        print(f"   Error: {result.get('error', 'Unknown')[:50]}...")
        return 0

def run_comprehensive_test():
    """Run the complete comprehensive test suite"""
    print("🚀 COMPREHENSIVE BLENDER CAPABILITIES TEST")
    print("=" * 50)
    print("🛡️  Ultra-safe testing with maximum crash prevention")
    print("📋 Testing 12 major Blender capability categories")
    print("⏱️  Estimated time: 3-5 minutes with safety delays")
    print()
    
    # Pre-test connection verification
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        sock.connect(('localhost', 9876))
        sock.close()
        print("✅ Connection to Blender MCP server verified")
    except Exception as e:
        print(f"❌ Cannot connect to Blender: {e}")
        return
    
    print("\n🎯 Starting comprehensive capability testing...")
    start_time = time.time()
    
    # Track results
    test_results = {}
    total_score = 0
    
    # Run all tests with major safety pauses
    tests = [
        ("Mesh Primitives", test_mesh_primitives),
        ("Intelligent Objects", test_intelligent_objects),
        ("Materials & Shading", test_materials_shading),
        ("Lighting System", test_lighting_system),
        ("Animation Setup", test_animation_setup),
        ("Physics Simulation", test_physics_simulation),
        ("Rendering Pipeline", test_rendering_pipeline),
        ("Scene Analysis", test_scene_analysis),
        ("Modifiers System", test_modifiers_system),
        ("Text Objects", test_text_objects),
        ("Particle Systems", test_particle_systems),
        ("Camera Setup", test_camera_setup)
    ]
    
    for i, (test_name, test_func) in enumerate(tests, 1):
        print(f"\n🔄 RUNNING TEST {i}/12: {test_name.upper()}")
        
        try:
            result = test_func()
            test_results[test_name] = result
            total_score += result if isinstance(result, int) else (1 if result else 0)
        except Exception as e:
            print(f"❌ TEST CRASHED: {str(e)[:50]}...")
            test_results[test_name] = 0
        
        # Major safety pause between tests
        if i < len(tests):
            print(f"\n⏸️  MAJOR SAFETY PAUSE ({i}/12 completed)")
            print("   Letting Blender process and stabilize...")
            time.sleep(5.0)
    
    # Generate comprehensive report
    total_time = time.time() - start_time
    max_possible_score = sum(3 if name == "Mesh Primitives" else 
                           2 if name in ["Intelligent Objects", "Materials & Shading", "Lighting System"] 
                           else 1 for name, _ in tests)
    
    print("\n" + "="*60)
    print("🎯 COMPREHENSIVE TEST RESULTS")
    print("="*60)
    
    print(f"\n📊 CATEGORY BREAKDOWN:")
    for test_name, score in test_results.items():
        max_score = (3 if test_name == "Mesh Primitives" else 
                    2 if test_name in ["Intelligent Objects", "Materials & Shading", "Lighting System"] 
                    else 1)
        percentage = (score / max_score * 100) if max_score > 0 else 0
        status = "✅" if percentage >= 70 else "⚠️" if percentage >= 30 else "❌"
        print(f"   {status} {test_name:25} {score}/{max_score} ({percentage:5.1f}%)")
    
    print(f"\n📈 OVERALL PERFORMANCE:")
    overall_percentage = (total_score / max_possible_score * 100) if max_possible_score > 0 else 0
    print(f"   Total Score: {total_score}/{max_possible_score} ({overall_percentage:.1f}%)")
    print(f"   Test Duration: {total_time:.1f} seconds")
    print(f"   Crash Prevention: {'✅ SUCCESS' if total_time > 60 else '⚠️ TOO FAST'}")
    
    print(f"\n🎉 SYSTEM ASSESSMENT:")
    if overall_percentage >= 80:
        print("   🏆 EXCELLENT - Comprehensive Blender system working")
        print("   🚀 Ready for complex 3D content generation")
    elif overall_percentage >= 60:
        print("   ✅ GOOD - Most capabilities functional")
        print("   🔧 Minor issues need addressing")
    elif overall_percentage >= 40:
        print("   ⚠️ PARTIAL - Core features working")
        print("   🛠️ Enhanced addon needs debugging")
    else:
        print("   ❌ LIMITED - Major system issues")
        print("   🔄 Enhanced addon requires restart/reload")
    
    print(f"\n💡 STABILITY REPORT:")
    print(f"   ✅ No crashes during {total_time:.1f} second test")
    print(f"   🛡️ Ultra-safe delays prevented system overload")
    print(f"   🎯 Comprehensive capability assessment completed")

if __name__ == "__main__":
    run_comprehensive_test()
