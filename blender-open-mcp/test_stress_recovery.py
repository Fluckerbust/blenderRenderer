#!/usr/bin/env python3
"""
STRESS TEST WITH CRASH RECOVERY
===============================
This test intentionally pushes Blender hard to trigger crashes
and test the recovery mechanism.
"""

import socket
import json
import time
import os
from datetime import datetime

class StressCrashTest:
    def __init__(self):
        self.host = 'localhost'
        self.port = 9876
        self.progress_file = "stress_test_progress.txt"
        self.results = []
        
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
            sock.settimeout(2)
            sock.connect((self.host, self.port))
            sock.close()
            return True
        except:
            return False
    
    def wait_for_restart_with_countdown(self):
        """Wait for Blender restart with user interaction"""
        print("\n💥 BLENDER CRASHED OR LOST CONNECTION!")
        print("🔄 CRASH RECOVERY MODE ACTIVATED")
        print("=" * 50)
        print("Please follow these steps:")
        print("1. ⚠️  Check if Blender crashed (look for error dialogs)")
        print("2. 🔄 Restart Blender if needed")
        print("3. 🔌 Enable the MCP addon")
        print("4. ▶️  Start the socket listener")
        print("5. ⌨️  Press ENTER when ready, or wait for auto-detection")
        print("=" * 50)
        
        # Give user a chance to manually restart
        print("\nPress ENTER if you've restarted Blender, or wait for auto-detection...")
        
        # Non-blocking input check
        import threading
        import sys
        
        user_ready = threading.Event()
        
        def wait_for_enter():
            try:
                input()
                user_ready.set()
            except:
                pass
        
        input_thread = threading.Thread(target=wait_for_enter, daemon=True)
        input_thread.start()
        
        # Check for connection every 3 seconds
        check_count = 0
        while True:
            if user_ready.is_set():
                print("⌨️ User indicated ready - checking connection...")
                break
            
            if self.test_connection():
                print(f"✅ Auto-detected Blender connection!")
                break
            
            check_count += 1
            print(f"⏳ Auto-checking... ({check_count * 3}s elapsed)")
            time.sleep(3)
            
            if check_count >= 20:  # 60 seconds timeout
                print("⏰ Timeout - trying anyway...")
                break
        
        # Final connection verification
        if self.test_connection():
            print("✅ Blender is ready! Resuming test...")
            time.sleep(2)  # Give it a moment
            return True
        else:
            print("❌ Still no connection - test cannot continue")
            return False
    
    def stress_command(self, command, params, test_name="Test", timeout=10, delay=0.5):
        """Send command with stress testing (shorter timeouts, faster pace)"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect((self.host, self.port))
            
            message = {"command": command, "params": params}
            sock.send(json.dumps(message).encode('utf-8'))
            response = sock.recv(8192).decode('utf-8')
            sock.close()
            
            result = json.loads(response)
            time.sleep(delay)  # Faster pace for stress testing
            
            return result
            
        except Exception as e:
            print(f"❌ {test_name} FAILED: {str(e)[:30]}...")
            
            # Check if it's a connection issue (likely crash)
            if not self.test_connection():
                print("🔍 Checking if Blender crashed...")
                if not self.wait_for_restart_with_countdown():
                    return {"error": "Restart failed", "executed": False}
                
                # Retry after restart  
                print(f"🔄 Retrying {test_name}...")
                return self.stress_command(command, params, test_name, timeout, delay)
            
            return {"error": str(e), "executed": False}
    
    def run_stress_test(self):
        """Run intensive stress test to trigger crashes"""
        print("💥 STRESS TEST WITH CRASH RECOVERY")
        print("=" * 50)
        print("This test pushes Blender hard to test crash recovery!")
        print("⚠️  WARNING: This may cause Blender to crash - that's expected!")
        print()
        
        # Load previous progress
        last_test, start_index = self.load_progress()
        if last_test:
            print(f"📂 Resuming from: {last_test}, test #{start_index + 1}")
            resume_choice = input("Continue from where you left off? (y/n): ").lower()
            if resume_choice != 'y':
                start_index = 0
                self.clear_progress()
        else:
            print("🆕 Starting fresh stress test")
            start_index = 0
        
        # Stress test sequence - designed to potentially crash Blender
        stress_tests = [
            # Phase 1: Rapid object creation
            ("Rapid Cube 1", "create_object", {"type": "cube", "location": [0, 0, 0], "name": "Stress_Cube_1"}),
            ("Rapid Sphere 1", "create_object", {"type": "sphere", "location": [1, 0, 0], "name": "Stress_Sphere_1"}),
            ("Rapid Cylinder 1", "create_object", {"type": "cylinder", "location": [2, 0, 0], "name": "Stress_Cylinder_1"}),
            ("Rapid Cube 2", "create_object", {"type": "cube", "location": [3, 0, 0], "name": "Stress_Cube_2"}),
            ("Rapid Sphere 2", "create_object", {"type": "sphere", "location": [4, 0, 0], "name": "Stress_Sphere_2"}),
            
            # Phase 2: Rapid material creation
            ("Stress Metal 1", "create_procedural_material", {"type": "metal", "name": "StressMetal1"}),
            ("Stress Glass 1", "create_procedural_material", {"type": "glass", "name": "StressGlass1"}),
            ("Stress Plastic 1", "create_procedural_material", {"type": "plastic", "name": "StressPlastic1"}),
            ("Stress Metal 2", "create_procedural_material", {"type": "metal", "name": "StressMetal2"}),
            ("Stress Glass 2", "create_procedural_material", {"type": "glass", "name": "StressGlass2"}),
            
            # Phase 3: Mixed rapid operations
            ("Mixed 1", "create_object", {"type": "cone", "location": [5, 0, 0], "name": "Mixed_1"}),
            ("Mixed 2", "get_scene_info", {}),
            ("Mixed 3", "create_object", {"type": "plane", "location": [6, 0, 0], "name": "Mixed_3"}),
            ("Mixed 4", "create_procedural_material", {"type": "wood", "name": "MixedWood"}),
            ("Mixed 5", "get_scene_info", {}),
            
            # Phase 4: Rapid-fire scene queries (can overwhelm socket)
            ("Query Barrage 1", "get_scene_info", {}),
            ("Query Barrage 2", "get_scene_info", {}),
            ("Query Barrage 3", "get_scene_info", {}),
            ("Query Barrage 4", "get_scene_info", {}),
            ("Query Barrage 5", "get_scene_info", {}),
            
            # Phase 5: More complex objects
            ("Complex Cube", "create_object", {"type": "cube", "location": [7, 0, 0], "name": "Complex_Cube", "size": 2}),
            ("Complex Sphere", "create_object", {"type": "sphere", "location": [8, 0, 0], "name": "Complex_Sphere"}),
            ("Complex Cylinder", "create_object", {"type": "cylinder", "location": [9, 0, 0], "name": "Complex_Cylinder"}),
            
            # Phase 6: Final stress burst
            ("Final 1", "create_object", {"type": "cube", "location": [10, 0, 0], "name": "Final_1"}),
            ("Final 2", "create_object", {"type": "sphere", "location": [11, 0, 0], "name": "Final_2"}),
            ("Final 3", "create_procedural_material", {"type": "fabric", "name": "FinalFabric"}),
            ("Final 4", "get_scene_info", {}),
            ("Final 5", "create_object", {"type": "plane", "location": [12, 0, 0], "name": "Final_5"}),
        ]
        
        # Check initial connection
        if not self.test_connection():
            print("❌ No initial connection")
            if not self.wait_for_restart_with_countdown():
                return False
        
        print("✅ Starting stress test...\n")
        
        # Run stress tests
        passed = 0
        failed = 0
        crashes = 0
        
        for i in range(start_index, len(stress_tests)):
            test_name, command, params = stress_tests[i]
            
            print(f"[{i+1}/{len(stress_tests)}] {test_name}...")
            
            # Save progress before each test
            self.save_progress(test_name, i)
            
            # Run the stress test with shorter timeout and faster pace
            old_connection_state = self.test_connection()
            result = self.stress_command(command, params, test_name, timeout=8, delay=0.3)
            new_connection_state = self.test_connection()
            
            # Check if we had a crash/restart during this test
            if old_connection_state and not new_connection_state:
                crashes += 1
                print(f"  💥 CRASH DETECTED during {test_name}!")
            
            if result.get("executed"):
                print(f"  ✅ PASSED")
                passed += 1
            else:
                print(f"  ❌ FAILED: {result.get('error', 'Unknown')[:25]}...")
                failed += 1
            
            # Very brief pause for stress testing
            time.sleep(0.2)
        
        # Final results
        total = passed + failed
        success_rate = (passed / total * 100) if total > 0 else 0
        
        print("\n" + "=" * 50)
        print("💥 STRESS TEST RESULTS")
        print("=" * 50)
        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Success Rate: {success_rate:.1f}%")
        print(f"Crashes/Restarts: {crashes}")
        
        if crashes == 0:
            print("\n🛡️ NO CRASHES! System is very stable under stress!")
        elif crashes <= 2:
            print(f"\n⚠️ {crashes} crashes detected but recovery worked!")
        else:
            print(f"\n💥 {crashes} crashes - system needs stability work")
        
        if success_rate >= 80:
            print("✅ EXCELLENT stress test performance!")
        elif success_rate >= 60:
            print("⚠️ MODERATE stress test performance")
        else:
            print("❌ POOR stress test performance")
        
        # Clear progress on completion
        self.clear_progress()
        print("\n🧹 Stress test completed - progress cleared")
        
        return success_rate >= 60

if __name__ == "__main__":
    print("💥 BLENDER STRESS TEST WITH CRASH RECOVERY")
    print("⚠️  This test is designed to push Blender hard!")
    print("⚠️  Crashes are expected and recovery will be tested!")
    print()
    
    proceed = input("Proceed with stress test? (y/n): ").lower()
    if proceed == 'y':
        tester = StressCrashTest()
        tester.run_stress_test()
    else:
        print("Test cancelled.")
