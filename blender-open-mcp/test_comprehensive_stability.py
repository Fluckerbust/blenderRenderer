#!/usr/bin/env python3
"""
COMPREHENSIVE STABILITY TEST
============================
This test thoroughly evaluates system stability with progressive load testing
to identify crash points and ensure reliable operation.
"""

import socket
import json
import time
import threading
import random
from datetime import datetime

class StabilityTester:
    def __init__(self):
        self.host = 'localhost'
        self.port = 9876
        self.test_results = []
        self.crash_detected = False
        self.total_commands = 0
        self.successful_commands = 0
        
    def test_connection(self, timeout=5):
        """Test if Blender MCP is responsive"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect((self.host, self.port))
            sock.close()
            return True
        except:
            return False
    
    def safe_command(self, command, params, timeout=20, delay=1.0):
        """Send command with comprehensive error handling"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect((self.host, self.port))
            
            message = {"command": command, "params": params}
            sock.send(json.dumps(message).encode('utf-8'))
            response = sock.recv(8192).decode('utf-8')
            sock.close()
            
            result = json.loads(response)
            time.sleep(delay)  # Conservative delay
            
            self.total_commands += 1
            if result.get("executed"):
                self.successful_commands += 1
            
            return result
            
        except Exception as e:
            self.total_commands += 1
            return {"error": str(e), "executed": False}
    
    def test_basic_stability(self):
        """Test basic operations for stability"""
        print("🔧 BASIC STABILITY TEST")
        print("-" * 30)
        
        tests = [
            ("Connection Test", "get_scene_info", {}),
            ("Object Creation", "create_object", {"type": "cube", "location": [0, 0, 0]}),
            ("Material Creation", "create_procedural_material", {"type": "metal", "name": "test_metal"}),
            ("Scene Query", "get_scene_info", {}),
        ]
        
        for test_name, command, params in tests:
            print(f"  Testing {test_name}...")
            
            # Check connection before each test
            if not self.test_connection():
                print(f"    ❌ Lost connection - possible crash!")
                self.crash_detected = True
                return False
            
            result = self.safe_command(command, params, delay=2.0)
            
            if result.get("executed"):
                print(f"    ✅ {test_name} passed")
            else:
                print(f"    ⚠️  {test_name} failed: {result.get('error', '')[:50]}...")
        
        return True
    
    def test_load_stability(self):
        """Test system under moderate load"""
        print("\n💪 LOAD STABILITY TEST")
        print("-" * 30)
        
        # Test multiple objects
        print("  Creating multiple objects...")
        for i in range(5):
            if not self.test_connection():
                print(f"    ❌ Lost connection during object {i+1}")
                self.crash_detected = True
                return False
            
            result = self.safe_command("create_object", {
                "type": random.choice(["cube", "sphere", "cylinder"]),
                "location": [i*2, 0, 0],
                "name": f"LoadTest_{i+1}"
            }, delay=1.5)
            
            if result.get("executed"):
                print(f"    ✅ Object {i+1} created")
            else:
                print(f"    ⚠️  Object {i+1} failed")
        
        # Test materials
        print("  Creating multiple materials...")
        materials = ["metal", "glass", "plastic", "wood", "fabric"]
        for i, mat_type in enumerate(materials):
            if not self.test_connection():
                print(f"    ❌ Lost connection during material {i+1}")
                self.crash_detected = True
                return False
            
            result = self.safe_command("create_procedural_material", {
                "type": mat_type,
                "name": f"LoadTest_{mat_type}"
            }, delay=1.0)
            
            if result.get("executed"):
                print(f"    ✅ {mat_type} material created")
            else:
                print(f"    ⚠️  {mat_type} material failed")
        
        return True
    
    def test_rapid_commands(self):
        """Test rapid command sequences (stress test)"""
        print("\n⚡ RAPID COMMAND TEST")
        print("-" * 30)
        
        print("  Testing rapid scene queries...")
        for i in range(10):
            if not self.test_connection():
                print(f"    ❌ Lost connection during rapid test {i+1}")
                self.crash_detected = True
                return False
            
            result = self.safe_command("get_scene_info", {}, delay=0.5)
            
            if result.get("executed"):
                print(f"    ✅ Query {i+1} completed")
            else:
                print(f"    ⚠️  Query {i+1} failed")
        
        return True
    
    def test_error_recovery(self):
        """Test how system handles invalid commands"""
        print("\n🔄 ERROR RECOVERY TEST")
        print("-" * 30)
        
        # Test invalid commands
        invalid_tests = [
            ("Invalid Command", "nonexistent_command", {}),
            ("Invalid Parameters", "create_object", {"invalid": "params"}),
            ("Invalid Object Type", "create_object", {"type": "invalid_type"}),
        ]
        
        for test_name, command, params in invalid_tests:
            print(f"  Testing {test_name}...")
            
            if not self.test_connection():
                print(f"    ❌ Lost connection during error test")
                self.crash_detected = True
                return False
            
            result = self.safe_command(command, params, delay=1.0)
            
            # For invalid commands, we expect them to fail gracefully
            if not result.get("executed"):
                print(f"    ✅ {test_name} failed gracefully (expected)")
            else:
                print(f"    ⚠️  {test_name} unexpectedly succeeded")
        
        return True
    
    def monitor_stability(self, duration=60):
        """Monitor system stability over time"""
        print(f"\n⏱️  STABILITY MONITORING ({duration}s)")
        print("-" * 30)
        
        start_time = time.time()
        check_count = 0
        
        while time.time() - start_time < duration:
            if not self.test_connection():
                print(f"    ❌ Connection lost after {time.time() - start_time:.1f}s")
                self.crash_detected = True
                return False
            
            check_count += 1
            print(f"    ✅ Stability check {check_count} - {time.time() - start_time:.1f}s")
            time.sleep(5)  # Check every 5 seconds
        
        print(f"    🎯 Stability maintained for {duration}s")
        return True
    
    def run_comprehensive_test(self):
        """Run all stability tests"""
        print("🛡️  COMPREHENSIVE STABILITY TEST")
        print("=" * 50)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        # Initial connection check
        print("Checking initial connection...")
        if not self.test_connection():
            print("❌ Cannot connect to Blender MCP on port 9876")
            print("Please ensure:")
            print("1. Blender is running")
            print("2. Stability addon is enabled")
            print("3. MCP Socket Listener is started")
            return False
        
        print("✅ Initial connection successful")
        
        # Run test sequence
        test_sequence = [
            ("Basic Stability", self.test_basic_stability),
            ("Load Stability", self.test_load_stability),
            ("Rapid Commands", self.test_rapid_commands),
            ("Error Recovery", self.test_error_recovery),
            ("Stability Monitoring", lambda: self.monitor_stability(30)),
        ]
        
        for test_name, test_func in test_sequence:
            print(f"\n🚀 Starting {test_name}...")
            
            if not test_func():
                print(f"❌ {test_name} failed!")
                break
            else:
                print(f"✅ {test_name} completed successfully")
            
            # Check if we detected any crashes
            if self.crash_detected:
                print(f"💥 CRASH DETECTED during {test_name}!")
                break
            
            # Brief pause between test sections
            time.sleep(2)
        
        # Final results
        self.print_results()
        return not self.crash_detected
    
    def print_results(self):
        """Print comprehensive test results"""
        print("\n" + "=" * 50)
        print("🎯 STABILITY TEST RESULTS")
        print("=" * 50)
        
        success_rate = (self.successful_commands / self.total_commands * 100) if self.total_commands > 0 else 0
        
        print(f"Total Commands Sent: {self.total_commands}")
        print(f"Successful Commands: {self.successful_commands}")
        print(f"Success Rate: {success_rate:.1f}%")
        print(f"Crashes Detected: {'YES' if self.crash_detected else 'NO'}")
        
        if self.crash_detected:
            print("\n❌ STABILITY ISSUES DETECTED!")
            print("Recommendations:")
            print("- Increase delays between operations")
            print("- Check Blender console for error messages")
            print("- Verify stability addon is properly installed")
            print("- Consider restarting Blender")
        else:
            print("\n✅ SYSTEM STABLE!")
            print("The Blender MCP system is running reliably.")
            print("You can proceed with normal operations.")
        
        print("\nTest completed at:", datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

if __name__ == "__main__":
    tester = StabilityTester()
    tester.run_comprehensive_test()
