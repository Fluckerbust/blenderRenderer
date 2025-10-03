#!/usr/bin/env python3
"""
RESILIENT STABILITY TEST - CRASH RECOVERY
==========================================
This test can pause when Blender crashes, wait for restart, and resume 
from exactly where it left off without losing progress.
"""

import socket
import json
import time
import threading
import random
import os
import pickle
from datetime import datetime

class ResilientStabilityTester:
    def __init__(self):
        self.host = 'localhost'
        self.port = 9876
        self.test_results = []
        self.crash_detected = False
        self.total_commands = 0
        self.successful_commands = 0
        
        # Progress tracking
        self.current_test_suite = ""
        self.current_test_index = 0
        self.progress_file = "test_progress.pkl"
        self.results_file = "test_results.json"
        
        # Load previous progress if exists
        self.load_progress()
        
    def save_progress(self):
        """Save current test progress to file"""
        progress = {
            'current_test_suite': self.current_test_suite,
            'current_test_index': self.current_test_index,
            'total_commands': self.total_commands,
            'successful_commands': self.successful_commands,
            'test_results': self.test_results,
            'timestamp': datetime.now().isoformat()
        }
        
        with open(self.progress_file, 'wb') as f:
            pickle.dump(progress, f)
        
        # Also save as human-readable JSON
        with open(self.results_file, 'w') as f:
            json.dump(progress, f, indent=2, default=str)
    
    def load_progress(self):
        """Load previous test progress if it exists"""
        if os.path.exists(self.progress_file):
            try:
                with open(self.progress_file, 'rb') as f:
                    progress = pickle.load(f)
                
                self.current_test_suite = progress.get('current_test_suite', "")
                self.current_test_index = progress.get('current_test_index', 0)
                self.total_commands = progress.get('total_commands', 0)
                self.successful_commands = progress.get('successful_commands', 0)
                self.test_results = progress.get('test_results', [])
                
                print(f"📂 Loaded previous progress:")
                print(f"   Last test suite: {self.current_test_suite}")
                print(f"   Last test index: {self.current_test_index}")
                print(f"   Commands so far: {self.total_commands}")
                
            except Exception as e:
                print(f"⚠️ Could not load progress: {e}")
                self.reset_progress()
        else:
            print("🆕 Starting fresh test session")
    
    def reset_progress(self):
        """Reset all progress tracking"""
        self.current_test_suite = ""
        self.current_test_index = 0
        self.total_commands = 0
        self.successful_commands = 0
        self.test_results = []
        
        # Remove progress files
        for file in [self.progress_file, self.results_file]:
            if os.path.exists(file):
                os.remove(file)
    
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
    
    def wait_for_blender_restart(self, max_wait=300):
        """Wait for Blender to restart and be ready"""
        print("\n💥 BLENDER CONNECTION LOST!")
        print("🔄 Waiting for Blender restart...")
        print("\nPlease:")
        print("1. Restart Blender")
        print("2. Enable the MCP addon")
        print("3. Start the socket listener")
        print("4. Press any key when ready (or wait for auto-detection)")
        
        start_time = time.time()
        check_interval = 5  # Check every 5 seconds
        
        while time.time() - start_time < max_wait:
            # Check if user pressed a key (non-blocking)
            try:
                import msvcrt
                if msvcrt.kbhit():
                    msvcrt.getch()
                    print("⌨️ Key pressed - checking connection...")
            except ImportError:
                pass  # Non-Windows systems
            
            # Auto-check connection
            if self.test_connection():
                print(f"✅ Blender reconnected after {time.time() - start_time:.1f} seconds!")
                return True
            
            print(f"⏳ Still waiting... ({time.time() - start_time:.0f}s elapsed)")
            time.sleep(check_interval)
        
        print(f"❌ Timeout waiting for Blender restart ({max_wait}s)")
        return False
    
    def safe_command_with_recovery(self, command, params, timeout=20, delay=1.0):
        """Send command with crash recovery"""
        max_retries = 3
        
        for attempt in range(max_retries):
            # Check connection first
            if not self.test_connection():
                print(f"❌ No connection (attempt {attempt + 1}/{max_retries})")
                
                if not self.wait_for_blender_restart():
                    return {"error": "Blender restart timeout", "executed": False}
                
                # Save progress after reconnection
                self.save_progress()
                continue
            
            # Try the command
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
                print(f"⚠️ Command failed (attempt {attempt + 1}/{max_retries}): {str(e)[:50]}...")
                
                if attempt < max_retries - 1:
                    time.sleep(2)  # Brief delay before retry
                
        # All retries failed
        self.total_commands += 1
        return {"error": "All retries failed", "executed": False}
    
    def run_test_with_recovery(self, test_name, test_function, test_data):
        """Run a test with crash recovery capabilities"""
        print(f"\n🚀 {test_name}")
        print("-" * 40)
        
        self.current_test_suite = test_name
        
        # Resume from where we left off
        start_index = self.current_test_index if self.current_test_suite == test_name else 0
        
        if start_index > 0:
            print(f"📍 Resuming from test {start_index + 1}/{len(test_data)}")
        
        for i in range(start_index, len(test_data)):
            self.current_test_index = i
            test_item = test_data[i]
            
            print(f"  [{i+1}/{len(test_data)}] {test_item.get('name', f'Test {i+1}')}...")
            
            # Save progress before each test
            self.save_progress()
            
            # Run the specific test
            result = test_function(test_item, i)
            
            # Record result
            test_result = {
                'test_suite': test_name,
                'test_index': i,
                'test_name': test_item.get('name', f'Test {i+1}'),
                'result': result,
                'timestamp': datetime.now().isoformat()
            }
            self.test_results.append(test_result)
            
            if result.get('executed'):
                print(f"    ✅ Passed")
            else:
                error_msg = result.get('error', 'Unknown error')
                print(f"    ❌ Failed: {error_msg[:40]}...")
            
            # Brief pause between tests
            time.sleep(1)
        
        # Reset index after completing suite
        self.current_test_index = 0
        self.save_progress()
        
        print(f"✅ {test_name} completed!")
        return True
    
    def test_basic_operations(self, test_item, index):
        """Test basic operations"""
        return self.safe_command_with_recovery(
            test_item['command'], 
            test_item['params'],
            delay=2.0
        )
    
    def test_object_creation(self, test_item, index):
        """Test object creation"""
        return self.safe_command_with_recovery(
            "create_object",
            {
                "type": test_item['type'],
                "location": [index*2, 0, 0],
                "name": f"Test_{test_item['type']}_{index}"
            },
            delay=1.5
        )
    
    def test_material_creation(self, test_item, index):
        """Test material creation"""
        return self.safe_command_with_recovery(
            "create_procedural_material",
            {
                "type": test_item['type'],
                "name": f"Test_{test_item['type']}_{index}"
            },
            delay=1.0
        )
    
    def test_scene_queries(self, test_item, index):
        """Test scene information queries"""
        return self.safe_command_with_recovery(
            "get_scene_info",
            {},
            delay=0.5
        )
    
    def run_comprehensive_resilient_test(self):
        """Run the comprehensive test with crash recovery"""
        print("🛡️ RESILIENT COMPREHENSIVE STABILITY TEST")
        print("=" * 60)
        print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("This test can recover from Blender crashes and resume!")
        print()
        
        # Initial connection check
        print("Checking initial connection...")
        if not self.test_connection():
            print("❌ Cannot connect to Blender MCP on port 9876")
            if not self.wait_for_blender_restart():
                return False
        
        print("✅ Initial connection successful")
        
        # Define test suites
        test_suites = [
            {
                'name': 'Basic Operations',
                'function': self.test_basic_operations,
                'data': [
                    {'name': 'Scene Info', 'command': 'get_scene_info', 'params': {}},
                    {'name': 'Scene Info Again', 'command': 'get_scene_info', 'params': {}},
                    {'name': 'Scene Info Third', 'command': 'get_scene_info', 'params': {}},
                ]
            },
            {
                'name': 'Object Creation',
                'function': self.test_object_creation,
                'data': [
                    {'name': 'Cube', 'type': 'cube'},
                    {'name': 'Sphere', 'type': 'sphere'},
                    {'name': 'Cylinder', 'type': 'cylinder'},
                    {'name': 'Plane', 'type': 'plane'},
                    {'name': 'Cone', 'type': 'cone'},
                ]
            },
            {
                'name': 'Material Creation',
                'function': self.test_material_creation,
                'data': [
                    {'name': 'Metal Material', 'type': 'metal'},
                    {'name': 'Glass Material', 'type': 'glass'},
                    {'name': 'Plastic Material', 'type': 'plastic'},
                    {'name': 'Wood Material', 'type': 'wood'},
                    {'name': 'Fabric Material', 'type': 'fabric'},
                ]
            },
            {
                'name': 'Rapid Scene Queries',
                'function': self.test_scene_queries,
                'data': [
                    {'name': f'Query {i+1}'} for i in range(10)
                ]
            },
        ]
        
        # Run each test suite
        for suite in test_suites:
            if not self.run_test_with_recovery(
                suite['name'], 
                suite['function'], 
                suite['data']
            ):
                print(f"❌ Test suite '{suite['name']}' failed!")
                break
        
        # Final results
        self.print_final_results()
        return True
    
    def print_final_results(self):
        """Print comprehensive final results"""
        print("\n" + "=" * 60)
        print("🎯 RESILIENT TEST RESULTS")
        print("=" * 60)
        
        success_rate = (self.successful_commands / self.total_commands * 100) if self.total_commands > 0 else 0
        
        print(f"Total Commands Attempted: {self.total_commands}")
        print(f"Successful Commands: {self.successful_commands}")
        print(f"Success Rate: {success_rate:.1f}%")
        
        # Test suite breakdown
        suite_results = {}
        for result in self.test_results:
            suite = result['test_suite']
            if suite not in suite_results:
                suite_results[suite] = {'total': 0, 'passed': 0}
            
            suite_results[suite]['total'] += 1
            if result['result'].get('executed'):
                suite_results[suite]['passed'] += 1
        
        print("\n📊 Test Suite Breakdown:")
        for suite, stats in suite_results.items():
            rate = (stats['passed'] / stats['total'] * 100) if stats['total'] > 0 else 0
            print(f"  {suite}: {stats['passed']}/{stats['total']} ({rate:.1f}%)")
        
        # Crash analysis
        crashes = len([r for r in self.test_results if 'restart' in str(r['result'].get('error', '').lower())])
        print(f"\nBlender Restarts Required: {crashes}")
        
        if success_rate >= 80:
            print("\n✅ SYSTEM HIGHLY STABLE!")
            print("The system performed well even with crash recovery.")
        elif success_rate >= 60:
            print("\n⚠️ SYSTEM MODERATELY STABLE")
            print("Some issues detected but recoverable.")
        else:
            print("\n❌ SYSTEM NEEDS IMPROVEMENT")
            print("Multiple stability issues found.")
        
        print(f"\nDetailed results saved to: {self.results_file}")
        print(f"Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Clean up progress file on successful completion
        if os.path.exists(self.progress_file):
            os.remove(self.progress_file)
            print("🧹 Cleaned up progress tracking file")

def main():
    print("🛡️ RESILIENT STABILITY TESTER")
    print("=" * 40)
    print("This test can recover from crashes and resume!")
    print()
    
    choice = input("Choose option:\n1. Start new test\n2. Resume previous test\n3. Clear progress and start fresh\nChoice (1-3): ").strip()
    
    tester = ResilientStabilityTester()
    
    if choice == "3":
        tester.reset_progress()
        print("🧹 Progress cleared, starting fresh")
    elif choice == "2" and not os.path.exists(tester.progress_file):
        print("⚠️ No previous progress found, starting new test")
    
    tester.run_comprehensive_resilient_test()

if __name__ == "__main__":
    main()
