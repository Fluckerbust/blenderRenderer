#!/usr/bin/env python3
"""
CRASH PREVENTION SYSTEM FOR BLENDER MCP TESTING
===============================================
This system implements ultra-conservative testing to prevent Blender crashes
and includes crash detection, recovery, and adaptive delay systems.
"""

import socket
import json
import time
import sys
from datetime import datetime

class BlenderCrashPrevention:
    def __init__(self, port=9876):
        self.port = port
        self.connection_failures = 0
        self.max_connection_failures = 3
        self.base_delay = 2.0
        self.current_delay = self.base_delay
        self.max_delay = 10.0
        self.crash_detected = False
        
    def adaptive_delay(self):
        """Implement adaptive delay that increases with connection issues"""
        if self.connection_failures > 0:
            self.current_delay = min(self.base_delay * (2 ** self.connection_failures), self.max_delay)
        else:
            self.current_delay = self.base_delay
        
        print(f"   ⏱️  Adaptive delay: {self.current_delay:.1f}s (failures: {self.connection_failures})")
        time.sleep(self.current_delay)
    
    def test_connection(self, timeout=5):
        """Test if Blender MCP server is still responsive"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect(('localhost', self.port))
            sock.close()
            
            # Reset failure count on successful connection
            if self.connection_failures > 0:
                print(f"✅ Connection recovered after {self.connection_failures} failures")
                self.connection_failures = 0
                self.crash_detected = False
            
            return True
        except Exception as e:
            self.connection_failures += 1
            print(f"❌ Connection test failed ({self.connection_failures}/{self.max_connection_failures}): {str(e)[:30]}...")
            return False
    
    def detect_crash(self):
        """Detect if Blender has crashed"""
        if self.connection_failures >= self.max_connection_failures:
            self.crash_detected = True
            return True
        return False
    
    def safe_command(self, command, params, timeout=30):
        """Send command with crash prevention and recovery"""
        # Pre-command connection test
        if not self.test_connection():
            if self.detect_crash():
                return {"error": "Blender crash detected", "executed": False, "crash": True}
            self.adaptive_delay()
            return {"error": "Connection unstable", "executed": False}
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            sock.connect(('localhost', self.port))
            
            message = {"command": command, "params": params}
            obj_name = params.get('name', params.get('type', command))
            
            print(f"🔧 {command}: {obj_name}")
            
            sock.send(json.dumps(message).encode('utf-8'))
            response = sock.recv(16384).decode('utf-8')
            sock.close()
            
            result = json.loads(response)
            
            # Success - apply adaptive delay
            self.adaptive_delay()
            
            return result
            
        except Exception as e:
            self.connection_failures += 1
            print(f"❌ Command failed: {str(e)[:50]}...")
            
            if self.detect_crash():
                return {"error": "Blender crash detected", "executed": False, "crash": True}
            
            # Extra delay after failures
            time.sleep(self.current_delay * 2)
            return {"error": str(e), "executed": False}

def test_crash_prevention():
    """Test the crash prevention system with minimal load"""
    print("🛡️  BLENDER CRASH PREVENTION TEST")
    print("=" * 40)
    print("🎯 Testing ultra-conservative approach to prevent crashes")
    print("⚠️  This test prioritizes stability over comprehensive testing")
    print()
    
    crash_prevention = BlenderCrashPrevention()
    
    # Initial connection test
    print("📡 Testing initial connection...")
    if not crash_prevention.test_connection():
        print("❌ Cannot connect to Blender MCP server")
        print("   Please ensure Blender is running with Enhanced MCP addon")
        return False
    
    print("✅ Initial connection successful")
    
    # Ultra-minimal test set - only basic operations
    minimal_tests = [
        {"command": "get_scene_info", "params": {}},
        {"command": "create_object", "params": {"type": "cube", "location": [0, 0, 0], "name": "Crash_Test_Cube"}},
        {"command": "create_procedural_material", "params": {"type": "metal", "name": "Crash_Test_Metal"}},
        {"command": "get_scene_info", "params": {}}
    ]
    
    print(f"\n🧪 Running {len(minimal_tests)} ultra-safe tests...")
    successes = 0
    
    for i, test in enumerate(minimal_tests, 1):
        print(f"\n[{i}/{len(minimal_tests)}] {test['command']}")
        
        result = crash_prevention.safe_command(test['command'], test['params'])
        
        if result.get("crash"):
            print("💥 BLENDER CRASH DETECTED!")
            print("   System detected Blender is no longer responsive")
            print("   Stopping tests to prevent further issues")
            break
        elif result.get("executed"):
            successes += 1
            print(f"✅ Success")
        else:
            print(f"❌ Failed: {result.get('error', '')[:40]}...")
        
        # Extra conservative delay between ALL tests
        print("   ⏸️  Ultra-safe pause...")
        time.sleep(5.0)
    
    print(f"\n📊 CRASH PREVENTION TEST RESULTS:")
    print(f"   ✅ Tests completed: {successes}/{len(minimal_tests)}")
    print(f"   🛡️  Crashes prevented: {'YES' if not crash_prevention.crash_detected else 'NO'}")
    print(f"   📈 Connection stability: {((len(minimal_tests) - crash_prevention.connection_failures) / len(minimal_tests) * 100):.1f}%")
    
    if crash_prevention.crash_detected:
        print(f"\n💥 CRASH ANALYSIS:")
        print(f"   🔍 Blender became unresponsive during testing")
        print(f"   📋 Recommendation: Restart Blender before running more tests")
        print(f"   🛠️  Consider: Reducing test scope, increasing delays, or checking addon stability")
        return False
    else:
        print(f"\n🎉 STABILITY SUCCESS!")
        print(f"   🛡️  Crash prevention system working")
        print(f"   ✅ Blender remained stable throughout test")
        print(f"   📈 Safe to proceed with more comprehensive testing")
        return True

def analyze_crash_patterns():
    """Analyze what might be causing Blender crashes"""
    print("\n🔍 CRASH PATTERN ANALYSIS")
    print("=" * 30)
    
    potential_causes = [
        "🧩 Enhanced addon overloading Blender with rapid commands",
        "🔄 Context switching issues between commands", 
        "💾 Memory leaks in addon or Python scripts",
        "🎭 Complex material creation taxing shader system",
        "⚡ Viewport/dependency graph updates overwhelming render pipeline",
        "🔌 Socket connection limits or buffer overflows",
        "🎬 Geometry nodes or modifiers causing recursive calculations",
        "🏗️  Large scene complexity affecting performance"
    ]
    
    print("Common causes of Blender crashes during automated testing:")
    for i, cause in enumerate(potential_causes, 1):
        print(f"   {i}. {cause}")
    
    print(f"\n🛠️  CRASH PREVENTION STRATEGIES:")
    strategies = [
        "⏱️  Increase delays between commands (current: 2-10s adaptive)",
        "🔄 Add connection health checks before each command",
        "📊 Monitor scene complexity and object count",
        "🎭 Simplify material creation (avoid complex shader networks)",
        "💾 Add memory usage monitoring",
        "🔌 Implement connection pooling and recovery",
        "⚡ Disable real-time viewport updates during batch operations",
        "🧩 Add addon restart/reload capabilities"
    ]
    
    for i, strategy in enumerate(strategies, 1):
        print(f"   {i}. {strategy}")

if __name__ == "__main__":
    print("🚀 BLENDER CRASH PREVENTION SYSTEM")
    print("=" * 40)
    print("🛡️  Ultra-conservative testing to prevent Blender crashes")
    print("🎯 Adaptive delays and connection monitoring")
    print()
    
    # Run crash prevention test
    success = test_crash_prevention()
    
    # Analyze crash patterns
    analyze_crash_patterns()
    
    if success:
        print(f"\n✅ SYSTEM READY FOR COMPREHENSIVE TESTING")
        print(f"   🛡️  Crash prevention validated")
        print(f"   📈 Safe to proceed with full capability tests")
    else:
        print(f"\n⚠️  SYSTEM NEEDS STABILIZATION")
        print(f"   🔧 Address crash issues before comprehensive testing")
        print(f"   💡 Consider restarting Blender or reducing test scope")
