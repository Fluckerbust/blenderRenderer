#!/usr/bin/env python3
"""
QUICK STABILITY CHECK
====================
A fast check to verify if the system is stable and ready for work.
Run this before starting any major tasks.
"""

import socket
import json
import time

def quick_stability_check():
    """Quick check for system stability"""
    print("⚡ QUICK STABILITY CHECK")
    print("=" * 30)
    
    # Test 1: Connection
    print("1. Testing connection...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(3)
        sock.connect(('localhost', 9876))
        sock.close()
        print("   ✅ Connection OK")
    except:
        print("   ❌ Connection FAILED")
        print("   Please start Blender and enable MCP addon")
        return False
    
    # Test 2: Basic command
    print("2. Testing basic command...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        sock.connect(('localhost', 9876))
        
        message = {"command": "get_scene_info", "params": {}}
        sock.send(json.dumps(message).encode('utf-8'))
        response = sock.recv(4096).decode('utf-8')
        sock.close()
        
        result = json.loads(response)
        if result.get("executed"):
            print("   ✅ Commands working")
        else:
            print("   ⚠️  Command failed but no crash")
    except Exception as e:
        print(f"   ❌ Command FAILED: {str(e)[:40]}...")
        return False
    
    # Test 3: Rapid test
    print("3. Testing rapid commands...")
    success_count = 0
    for i in range(3):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(5)
            sock.connect(('localhost', 9876))
            
            message = {"command": "get_scene_info", "params": {}}
            sock.send(json.dumps(message).encode('utf-8'))
            response = sock.recv(4096).decode('utf-8')
            sock.close()
            
            result = json.loads(response)
            if result.get("executed"):
                success_count += 1
            
            time.sleep(0.5)  # Brief delay
        except:
            pass
    
    if success_count >= 2:
        print(f"   ✅ Rapid test OK ({success_count}/3)")
    else:
        print(f"   ⚠️  Rapid test unstable ({success_count}/3)")
    
    print("\n🎯 QUICK CHECK COMPLETE")
    
    if success_count >= 2:
        print("✅ System appears STABLE - ready for work!")
        return True
    else:
        print("⚠️  System may be UNSTABLE - use caution")
        return False

if __name__ == "__main__":
    stable = quick_stability_check()
    
    if stable:
        print("\n💡 Tips for maintaining stability:")
        print("   - Keep delays between operations")
        print("   - Monitor for connection issues")
        print("   - Restart if you notice slowdowns")
    else:
        print("\n🔧 Troubleshooting:")
        print("   - Restart Blender")
        print("   - Check addon is enabled")
        print("   - Run full stability test")
