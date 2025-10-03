#!/usr/bin/env python3
"""
FOCUSED ISSUE DIAGNOSIS TEST
============================
This test specifically targets the issues found in the comprehensive test:
1. Material API compatibility issues
2. Advanced command handler implementation
3. Connection stability under load
"""

import socket
import json
import time

def safe_command(command, params, timeout=30, delay=3.0):
    """Send command with comprehensive error tracking"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(('localhost', 9876))
        
        message = {"command": command, "params": params}
        obj_name = params.get('name', params.get('type', command))
        
        print(f"🔧 {command}: {obj_name}")
        
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(16384).decode('utf-8')
        sock.close()
        
        result = json.loads(response)
        time.sleep(delay)
        
        if result.get("executed"):
            print(f"✅ SUCCESS")
            return result, None
        else:
            error = result.get('error', 'Unknown error')
            print(f"❌ FAILED: {error[:60]}...")
            return result, error
                
    except Exception as e:
        error = str(e)
        print(f"❌ EXCEPTION: {error[:60]}...")
        time.sleep(delay * 2)
        return {"error": error, "executed": False}, error

def test_material_api_issues():
    """Test specific material types that were failing"""
    print("\n" + "="*50)
    print("🎨 TESTING MATERIAL API ISSUES")
    print("="*50)
    
    # Test materials that were working vs failing
    materials = [
        # Working materials (from previous tests)
        {"type": "metal", "name": "Test_Metal_Working"},
        {"type": "glass", "name": "Test_Glass_Working"},
        
        # Previously failing materials
        {"type": "wood", "wood_type": "oak", "name": "Test_Wood_Oak_Failing"},
        {"type": "stone", "stone_type": "granite", "name": "Test_Stone_Granite_Failing"},
        {"type": "fabric", "fabric_type": "cotton", "name": "Test_Fabric_Cotton_Failing"}
    ]
    
    results = {}
    
    for material in materials:
        print(f"\n🧪 Testing: {material['name']}")
        result, error = safe_command("create_procedural_material", material)
        
        status = "SUCCESS" if result.get("executed") else "FAILED"
        results[material['name']] = {
            "status": status,
            "error": error,
            "material_type": material['type']
        }
        
        time.sleep(2.0)  # Extra safety
    
    return results

def test_advanced_command_handlers():
    """Test which advanced commands are implemented vs missing"""
    print("\n" + "="*50)
    print("🔧 TESTING ADVANCED COMMAND HANDLERS")
    print("="*50)
    
    # Test commands that should exist based on comprehensive test
    commands_to_test = [
        ("setup_animation_rig", {"type": "simple_animation", "target": "Cube"}),
        ("setup_physics_simulation", {"type": "rigid_body", "target": "Cube"}),
        ("setup_rendering_pipeline", {"engine": "EEVEE", "quality": "preview"}),
        ("setup_lighting_environment", {"type": "studio_lighting", "setup": "three_point"}),
        ("create_fx_system", {"type": "particle_fire", "intensity": 1.0}),
        ("create_geometry_network", {"type": "procedural_building", "floors": 2}),
        ("analyze_scene", {"type": "comprehensive", "include_performance": True})
    ]
    
    results = {}
    
    for command, params in commands_to_test:
        print(f"\n🧪 Testing command: {command}")
        result, error = safe_command(command, params)
        
        if error and "Unknown command" in error:
            status = "NOT_IMPLEMENTED"
        elif result.get("executed"):
            status = "IMPLEMENTED_WORKING"
        else:
            status = "IMPLEMENTED_BROKEN"
        
        results[command] = {
            "status": status,
            "error": error
        }
        
        time.sleep(2.0)
    
    return results

def test_connection_stability():
    """Test connection stability under moderate load"""
    print("\n" + "="*50)
    print("🔌 TESTING CONNECTION STABILITY")
    print("="*50)
    
    # Test rapid but safe object creation
    results = {"successful_commands": 0, "failed_commands": 0, "connection_drops": 0}
    
    for i in range(10):
        print(f"\n🧪 Stability test {i+1}/10")
        
        # Test basic object creation
        result, error = safe_command("create_object", {
            "type": "cube",
            "location": [i*2, 0, 0],
            "name": f"Stability_Test_{i+1}"
        })
        
        if error and ("Connection" in error or "timeout" in error.lower()):
            results["connection_drops"] += 1
        elif result.get("executed"):
            results["successful_commands"] += 1
        else:
            results["failed_commands"] += 1
        
        time.sleep(1.5)  # Moderate delay
    
    return results

def analyze_and_prioritize_issues():
    """Run all diagnostic tests and create issue priority list"""
    print("🔍 FOCUSED ISSUE DIAGNOSIS")
    print("="*50)
    
    # Run diagnostic tests
    material_results = test_material_api_issues()
    command_results = test_advanced_command_handlers()
    stability_results = test_connection_stability()
    
    # Analyze results
    print("\n" + "="*60)
    print("📊 ISSUE ANALYSIS AND PRIORITIZATION")
    print("="*60)
    
    issues_found = []
    
    # Analyze material issues
    print("\n🎨 MATERIAL API ANALYSIS:")
    working_materials = [name for name, result in material_results.items() if result['status'] == 'SUCCESS']
    failing_materials = [name for name, result in material_results.items() if result['status'] == 'FAILED']
    
    print(f"   ✅ Working materials: {len(working_materials)}")
    print(f"   ❌ Failing materials: {len(failing_materials)}")
    
    if failing_materials:
        print(f"   🔧 Failed materials: {', '.join([m.split('_')[1] for m in failing_materials])}")
        issues_found.append({
            "priority": "HIGH",
            "category": "Material API",
            "issue": "Blender 4.5 API compatibility for advanced materials",
            "affected": failing_materials
        })
    
    # Analyze command implementation
    print(f"\n🔧 COMMAND HANDLER ANALYSIS:")
    implemented_working = [cmd for cmd, result in command_results.items() if result['status'] == 'IMPLEMENTED_WORKING']
    implemented_broken = [cmd for cmd, result in command_results.items() if result['status'] == 'IMPLEMENTED_BROKEN']
    not_implemented = [cmd for cmd, result in command_results.items() if result['status'] == 'NOT_IMPLEMENTED']
    
    print(f"   ✅ Working commands: {len(implemented_working)}")
    print(f"   ⚠️  Broken commands: {len(implemented_broken)}")
    print(f"   ❌ Missing commands: {len(not_implemented)}")
    
    if not_implemented:
        print(f"   🔧 Missing: {', '.join(not_implemented)}")
        issues_found.append({
            "priority": "CRITICAL",
            "category": "Command Implementation",
            "issue": "Advanced command handlers not implemented",
            "affected": not_implemented
        })
    
    if implemented_broken:
        issues_found.append({
            "priority": "HIGH",
            "category": "Command Bugs",
            "issue": "Implemented commands have execution errors",
            "affected": implemented_broken
        })
    
    # Analyze stability
    print(f"\n🔌 CONNECTION STABILITY ANALYSIS:")
    total_tests = stability_results["successful_commands"] + stability_results["failed_commands"] + stability_results["connection_drops"]
    success_rate = (stability_results["successful_commands"] / total_tests * 100) if total_tests > 0 else 0
    
    print(f"   📈 Success rate: {success_rate:.1f}%")
    print(f"   🔌 Connection drops: {stability_results['connection_drops']}")
    print(f"   ❌ Failed commands: {stability_results['failed_commands']}")
    
    if stability_results["connection_drops"] > 0:
        issues_found.append({
            "priority": "CRITICAL",
            "category": "Connection Stability",
            "issue": "Connection drops during moderate load",
            "affected": f"{stability_results['connection_drops']} drops in 10 tests"
        })
    
    if success_rate < 80:
        issues_found.append({
            "priority": "HIGH",
            "category": "Reliability",
            "issue": f"Low success rate ({success_rate:.1f}%)",
            "affected": f"{stability_results['failed_commands']} failed commands"
        })
    
    # Prioritize issues
    print(f"\n🎯 PRIORITIZED ISSUE LIST:")
    critical_issues = [issue for issue in issues_found if issue['priority'] == 'CRITICAL']
    high_issues = [issue for issue in issues_found if issue['priority'] == 'HIGH']
    
    print(f"\n🚨 CRITICAL ISSUES ({len(critical_issues)}):")
    for i, issue in enumerate(critical_issues, 1):
        print(f"   {i}. {issue['category']}: {issue['issue']}")
        print(f"      Affected: {issue['affected']}")
    
    print(f"\n⚠️  HIGH PRIORITY ISSUES ({len(high_issues)}):")
    for i, issue in enumerate(high_issues, 1):
        print(f"   {i}. {issue['category']}: {issue['issue']}")
        print(f"      Affected: {issue['affected']}")
    
    return issues_found

if __name__ == "__main__":
    issues = analyze_and_prioritize_issues()
    
    print(f"\n🏆 DIAGNOSIS COMPLETE")
    print(f"   📋 Total issues identified: {len(issues)}")
    print(f"   🚨 Critical issues: {len([i for i in issues if i['priority'] == 'CRITICAL'])}")
    print(f"   ⚠️  High priority issues: {len([i for i in issues if i['priority'] == 'HIGH'])}")
    print(f"\n🔧 Ready to begin systematic issue resolution!")
