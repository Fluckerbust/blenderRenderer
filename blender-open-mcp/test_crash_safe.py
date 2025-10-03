#!/usr/bin/env python3
"""
CRASH-SAFE STABILITY TEST
========================
Simple test that pauses when Blender crashes, waits for restart, 
and continues from exactly where it left off.
"""

import socket
import json
import time
import os
from datetime import datetime

class CrashSafeTest:
    def __init__(self):
        self.host = 'localhost'
        self.port = 9876
        self.progress_file = "crash_safe_progress.txt"
        
    def save_progress(self, test_name, test_index):
        """Save current progress"""
        with open(self.progress_file, 'w') as f:
            f.write(f"{test_name}|{test_index}|{datetime.now().isoformat()}")
    
    def load_progress(self):
        """Load saved progress"""
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'r') as f:
                    data = f.read().strip().split('|')
                    return data[0], int(data[1])
            except:
                return None, 0
        return None, 0
    
    def clear_progress(self):
        """Clear progress file"""
        if os.path.exists(self.progress_file):
            os.remove(self.progress_file)
    
    def test_connection(self):
        """Quick connection test"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(3)
            sock.connect((self.host, self.port))
            sock.close()
            return True
        except:
            return False
    
    def wait_for_restart(self):
        """Wait for Blender restart"""
        print("\n💥 BLENDER CRASHED OR DISCONNECTED!")
        print("🔄 Please restart Blender and enable the MCP addon")
        print("💡 The test will automatically resume from where it left off")
        print("\nWaiting for connection...")
        
        while True:
            if self.test_connection():
                print("✅ Blender is back online!")
                time.sleep(2)  # Give it a moment to fully initialize
                return True
            
            print("⏳ Still waiting... (checking every 5 seconds)")
            time.sleep(5)
    
    def safe_command(self, command, params, test_name="Test", delay=1.0):
        """Send command with crash detection"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(15)
            sock.connect((self.host, self.port))
            
            message = {"command": command, "params": params}
            sock.send(json.dumps(message).encode('utf-8'))
            response = sock.recv(8192).decode('utf-8')
            sock.close()
            
            result = json.loads(response)
            time.sleep(delay)
            
            return result
            
        except Exception as e:
            print(f"❌ {test_name} failed: {str(e)[:50]}...")
            
            # Check if it's a connection issue (likely crash)
            if not self.test_connection():
                if not self.wait_for_restart():
                    return {"error": "Restart failed", "executed": False}
                
                # Retry after restart
                return self.safe_command(command, params, test_name, delay)
            
            return {"error": str(e), "executed": False}
    
    def run_crash_safe_test(self):
        """Run the crash-safe test"""
        print("🛡️ CRASH-SAFE STABILITY TEST")
        print("=" * 40)
        print("This test will pause on crashes and resume automatically!")
        print()
        
        # Load previous progress
        last_test, start_index = self.load_progress()
        if last_test:
            print(f"📂 Resuming from: {last_test}, test #{start_index + 1}")
        else:
            print("🆕 Starting fresh test")
        
        # Define all tests
        all_tests = [
            # Basic connection tests
            ("Connection Test 1", "get_scene_info", {}),
            ("Connection Test 2", "get_scene_info", {}),
            ("Connection Test 3", "get_scene_info", {}),
            
            # Object creation tests
            ("Create Cube", "create_object", {"type": "cube", "location": [0, 0, 0], "name": "Crash_Test_Cube"}),
            ("Create Sphere", "create_object", {"type": "sphere", "location": [2, 0, 0], "name": "Crash_Test_Sphere"}),
            ("Create Cylinder", "create_object", {"type": "cylinder", "location": [4, 0, 0], "name": "Crash_Test_Cylinder"}),
            ("Create Plane", "create_object", {"type": "plane", "location": [6, 0, 0], "name": "Crash_Test_Plane"}),
            ("Create Cone", "create_object", {"type": "cone", "location": [8, 0, 0], "name": "Crash_Test_Cone"}),
            
            # Material tests
            ("Metal Material", "create_procedural_material", {"type": "metal", "name": "Crash_Test_Metal"}),
            ("Glass Material", "create_procedural_material", {"type": "glass", "name": "Crash_Test_Glass"}),
            ("Plastic Material", "create_procedural_material", {"type": "plastic", "name": "Crash_Test_Plastic"}),
            ("Wood Material", "create_procedural_material", {"type": "wood", "name": "Crash_Test_Wood"}),
            
            # Rapid tests
            ("Rapid Test 1", "get_scene_info", {}),
            ("Rapid Test 2", "get_scene_info", {}),
            ("Rapid Test 3", "get_scene_info", {}),
            ("Rapid Test 4", "get_scene_info", {}),
            ("Rapid Test 5", "get_scene_info", {}),
            
            # Stress tests
            ("Stress Object 1", "create_object", {"type": "cube", "location": [10, 0, 0], "name": "Stress_1"}),
            ("Stress Object 2", "create_object", {"type": "sphere", "location": [12, 0, 0], "name": "Stress_2"}),
            ("Stress Object 3", "create_object", {"type": "cylinder", "location": [14, 0, 0], "name": "Stress_3"}),
        ]
        
        # Find starting point
        if last_test:
            start_index = next((i for i, (name, _, _) in enumerate(all_tests) if name == last_test), start_index)
        else:
            start_index = 0
        
        # Check initial connection
        if not self.test_connection():
            print("❌ No initial connection")
            if not self.wait_for_restart():
                return False
        
        print("✅ Starting tests...\n")
        
        # Run tests
        passed = 0
        failed = 0
        
        for i in range(start_index, len(all_tests)):
            test_name, command, params = all_tests[i]
            
            print(f"[{i+1}/{len(all_tests)}] {test_name}...")
            
            # Save progress before each test
            self.save_progress(test_name, i)
            
            # Run the test
            result = self.safe_command(command, params, test_name, delay=1.5)
            
            if result.get("executed"):
                print(f"  ✅ PASSED")
                passed += 1
            else:
                print(f"  ❌ FAILED: {result.get('error', 'Unknown error')[:30]}...")
                failed += 1
            
            # Brief pause between tests
            time.sleep(1)
        
        # Final results
        total = passed + failed
        success_rate = (passed / total * 100) if total > 0 else 0
        
        print("\n" + "=" * 40)
        print("🎯 CRASH-SAFE TEST RESULTS")
        print("=" * 40)
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Success Rate: {success_rate:.1f}%")
        
        if success_rate >= 80:
            print("\n✅ EXCELLENT STABILITY!")
        elif success_rate >= 60:
            print("\n⚠️ MODERATE STABILITY")
        else:
            print("\n❌ POOR STABILITY - NEEDS WORK")
        
        # Clear progress on successful completion
        self.clear_progress()
        print("\n🧹 Test completed - progress cleared")
        
        return success_rate >= 60

def main():
    print("Choose option:")
    print("1. Start new crash-safe test")
    print("2. Resume previous test (if any)")
    print("3. Clear progress and start fresh")
    
    choice = input("Choice (1-3): ").strip()
    
    tester = CrashSafeTest()
    
    if choice == "3":
        tester.clear_progress()
        print("🧹 Progress cleared")
    
    tester.run_crash_safe_test()

if __name__ == "__main__":
    main()
