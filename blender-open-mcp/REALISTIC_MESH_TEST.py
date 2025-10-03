#!/usr/bin/env python3
"""
REALISTIC MESH TEST - Testing What Actually Works
==================================================

This test focuses on the ACTUAL capabilities of the current Blender addon:
- ✅ All mesh primitives (cube, sphere, cylinder, etc.)
- ✅ Different locations, rotations, scales
- ✅ Complex mesh variations with parameters
- ✅ Scene information queries
- ✅ Large-scale object creation

NO fake lights/cameras - just awesome mesh primitives!
"""

import socket
import json
import time
import sys
from typing import Dict, Any, List, Optional

class RealisticBlenderTest:
    def __init__(self, host='localhost', port=9876):
        self.host = host
        self.port = port
        self.sock = None
        self.test_count = 0
        self.passed_count = 0
        self.current_category = ""
        
    def connect(self) -> bool:
        """Connect to Blender"""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((self.host, self.port))
            self.sock.settimeout(10.0)
            return True
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from Blender"""
        if self.sock:
            try:
                self.sock.close()
            except:
                pass
            self.sock = None
    
    def send_command(self, command: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send command to Blender addon"""
        message = {"command": command, "params": params}
        data = json.dumps(message).encode('utf-8')
        
        self.sock.send(data)
        response = self.sock.recv(8192)
        return json.loads(response.decode('utf-8'))
    
    def test_command(self, name: str, command: str, params: Dict[str, Any]) -> bool:
        """Test a single command"""
        self.test_count += 1
        try:
            print(f"🔧 {command}: {params.get('name', 'unnamed')}")
            
            result = self.send_command(command, params)
            
            if "error" in result:
                print(f"   ❌ FAILED: {result['error'][:50]}...")
                return False
            else:
                print(f"   ✅ PASSED")
                self.passed_count += 1
                return True
                
        except Exception as e:
            print(f"   ❌ FAILED: {str(e)[:50]}...")
            return False
    
    def category_header(self, category: str):
        """Print category header"""
        self.current_category = category
        print(f"\\n🚀 REALISTIC TEST CATEGORY: {category}")
        print("=" * 80)
    
    def category_results(self, passed: int, total: int):
        """Print category results"""
        percentage = (passed/total*100) if total > 0 else 0
        print(f"\\n📊 {self.current_category}: {passed}/{total} tests passed ({percentage:.1f}%)")
    
    def run_all_tests(self):
        """Run all realistic mesh tests"""
        print("🚀 REALISTIC MESH TEST - Testing What Actually Works!")
        print("=" * 80)
        print("This test focuses on REAL Blender mesh primitives with parameters!")
        print("No fake lights/cameras - just awesome mesh creation!")
        
        if not self.connect():
            print("❌ Cannot connect to Blender. Make sure addon is running!")
            return False
        
        print("✅ Connected to Blender MCP - starting realistic tests...\\n")
        
        # Category 1: Basic Mesh Primitives
        self.category_header("🔷 1. BASIC MESH PRIMITIVES")
        passed = 0
        total = 0
        
        # Test all supported mesh types
        mesh_tests = [
            ("Cube", {"type": "cube", "name": "Test_Cube", "location": [0, 0, 0]}),
            ("Plane", {"type": "plane", "name": "Test_Plane", "location": [2, 0, 0]}),
            ("Circle", {"type": "circle", "name": "Test_Circle", "location": [4, 0, 0]}),
            ("UV Sphere", {"type": "uv_sphere", "name": "Test_UVSphere", "location": [6, 0, 0]}),
            ("Icosphere", {"type": "icosphere", "name": "Test_Icosphere", "location": [8, 0, 0]}),
            ("Cylinder", {"type": "cylinder", "name": "Test_Cylinder", "location": [10, 0, 0]}),
            ("Cone", {"type": "cone", "name": "Test_Cone", "location": [12, 0, 0]}),
            ("Torus", {"type": "torus", "name": "Test_Torus", "location": [14, 0, 0]}),
            ("Grid", {"type": "grid", "name": "Test_Grid", "location": [16, 0, 0]}),
            ("Monkey (Suzanne)", {"type": "monkey", "name": "Test_Suzanne", "location": [18, 0, 0]}),
        ]
        
        for name, params in mesh_tests:
            total += 1
            if self.test_command(name, "create_object", params):
                passed += 1
        
        self.category_results(passed, total)
        
        # Category 2: Advanced Mesh Parameters
        self.category_header("🎛️ 2. ADVANCED MESH PARAMETERS")
        passed2 = 0
        total2 = 0
        
        advanced_tests = [
            ("Large Sphere", {"type": "uv_sphere", "name": "Large_Sphere", "location": [0, 2, 0], "radius": 2.5, "segments": 64}),
            ("Detailed Cylinder", {"type": "cylinder", "name": "Detailed_Cylinder", "location": [2, 2, 0], "vertices": 64, "radius": 1.5, "depth": 3.0}),
            ("Complex Torus", {"type": "torus", "name": "Complex_Torus", "location": [4, 2, 0], "major_radius": 2.0, "minor_radius": 0.5, "major_segments": 64}),
            ("High-Res Grid", {"type": "grid", "name": "HighRes_Grid", "location": [6, 2, 0], "x_subdivisions": 20, "y_subdivisions": 20, "size": 3.0}),
            ("Small Icosphere", {"type": "icosphere", "name": "Small_Icosphere", "location": [8, 2, 0], "subdivisions": 4, "radius": 0.5}),
            ("Thin Cone", {"type": "cone", "name": "Thin_Cone", "location": [10, 2, 0], "vertices": 16, "radius1": 0.2, "depth": 4.0}),
            ("Wide Plane", {"type": "plane", "name": "Wide_Plane", "location": [12, 2, 0], "size": 5.0}),
            ("Circle Fan", {"type": "circle", "name": "Circle_Fan", "location": [14, 2, 0], "vertices": 8, "fill_type": "TRIFAN"}),
        ]
        
        for name, params in advanced_tests:
            total2 += 1
            if self.test_command(name, "create_object", params):
                passed2 += 1
        
        self.category_results(passed2, total2)
        
        # Category 3: Positioning & Transformation
        self.category_header("📐 3. POSITIONING & TRANSFORMATION")
        passed3 = 0
        total3 = 0
        
        transform_tests = [
            ("High Cube", {"type": "cube", "name": "High_Cube", "location": [0, 4, 5]}),
            ("Rotated Cylinder", {"type": "cylinder", "name": "Rotated_Cylinder", "location": [2, 4, 0], "rotation": [0, 1.57, 0]}),
            ("Scaled Sphere", {"type": "uv_sphere", "name": "Scaled_Sphere", "location": [4, 4, 0], "scale": [2, 1, 0.5]}),
            ("Tilted Cone", {"type": "cone", "name": "Tilted_Cone", "location": [6, 4, 0], "rotation": [0.5, 0, 0.5]}),
            ("Stretched Torus", {"type": "torus", "name": "Stretched_Torus", "location": [8, 4, 0], "scale": [3, 1, 1]}),
            ("Tiny Monkey", {"type": "monkey", "name": "Tiny_Monkey", "location": [10, 4, 2], "scale": [0.3, 0.3, 0.3]}),
        ]
        
        for name, params in transform_tests:
            total3 += 1
            if self.test_command(name, "create_object", params):
                passed3 += 1
        
        self.category_results(passed3, total3)
        
        # Category 4: Scene Information
        self.category_header("🔍 4. SCENE INFORMATION")
        passed4 = 0
        total4 = 0
        
        info_tests = [
            ("Scene Info 1", "get_scene_info", {}),
            ("Scene Info 2", "get_scene_info", {}),
            ("Scene Info 3", "get_scene_info", {}),
        ]
        
        for name, command, params in info_tests:
            total4 += 1
            if self.test_command(name, command, params):
                passed4 += 1
        
        self.category_results(passed4, total4)
        
        # Category 5: Stress Test - Mass Creation
        self.category_header("🏋️ 5. STRESS TEST - MASS CREATION")
        passed5 = 0
        total5 = 0
        
        # Create a grid of objects
        for x in range(5):
            for y in range(3):
                total5 += 1
                object_types = ["cube", "sphere", "cylinder", "cone", "torus"]
                obj_type = object_types[total5 % len(object_types)]
                
                params = {
                    "type": obj_type,
                    "name": f"Grid_{obj_type}_{x}_{y}",
                    "location": [x * 2, y * 2 + 6, 0],
                    "scale": [0.8, 0.8, 0.8]
                }
                
                if self.test_command(f"Grid Object {total5}", "create_object", params):
                    passed5 += 1
        
        self.category_results(passed5, total5)
        
        # Final Results
        total_passed = passed + passed2 + passed3 + passed4 + passed5
        total_tests = total + total2 + total3 + total4 + total5
        
        print("\\n" + "=" * 80)
        print("🎯 REALISTIC MESH TEST - FINAL RESULTS")
        print("=" * 80)
        print(f"📊 Total Tests: {total_tests}")
        print(f"✅ Passed: {total_passed}")
        print(f"❌ Failed: {total_tests - total_passed}")
        print(f"📈 Success Rate: {(total_passed/total_tests*100):.1f}%")
        
        print(f"\\n📊 Category Breakdown:")
        print(f"  ✅ 🔷 Basic Mesh Primitives: {passed}/{total} ({(passed/total*100):.1f}%)")
        print(f"  ✅ 🎛️ Advanced Parameters: {passed2}/{total2} ({(passed2/total2*100):.1f}%)")
        print(f"  ✅ 📐 Positioning & Transform: {passed3}/{total3} ({(passed3/total3*100):.1f}%)")
        print(f"  ✅ 🔍 Scene Information: {passed4}/{total4} ({(passed4/total4*100):.1f}%)")
        print(f"  ✅ 🏋️ Mass Creation Stress: {passed5}/{total5} ({(passed5/total5*100):.1f}%)")
        
        if total_passed/total_tests > 0.9:
            print("\\n🏆 EXCELLENT! Realistic mesh test achieved outstanding results!")
        elif total_passed/total_tests > 0.8:
            print("\\n🎉 GREAT! Realistic mesh test achieved great results!")
        else:
            print("\\n⚠️ Some issues detected. Check Blender addon functionality.")
        
        print("\\n🎉 REALISTIC MESH TEST IS COMPLETE!")
        print("This test focused on REAL Blender capabilities - mesh primitives with parameters!")
        
        self.disconnect()
        return True

if __name__ == "__main__":
    print("🚀 REALISTIC MESH TEST")
    print("======================")
    print("Testing actual Blender addon capabilities!")
    print("Ready to run the realistic test? (y/n): ", end="")
    
    response = input().lower().strip()
    if response == 'y' or response == 'yes':
        test = RealisticBlenderTest()
        test.run_all_tests()
    else:
        print("Test cancelled.")
