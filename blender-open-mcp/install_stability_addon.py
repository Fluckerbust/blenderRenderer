#!/usr/bin/env python3
"""
STABILITY ADDON INSTALLER
=========================
This script helps install the stability-focused addon into Blender
and enables it for crash prevention.
"""

import shutil
import os
import sys
from pathlib import Path

def get_blender_addon_path():
    """Try to find Blender addon installation path"""
    
    # Common Blender addon paths
    potential_paths = [
        # Windows paths
        os.path.expanduser("~/AppData/Roaming/Blender Foundation/Blender/4.5/scripts/addons"),
        os.path.expanduser("~/AppData/Roaming/Blender Foundation/Blender/4.4/scripts/addons"),
        os.path.expanduser("~/AppData/Roaming/Blender Foundation/Blender/4.3/scripts/addons"),
        
        # Alternative Windows locations
        "C:/Program Files/Blender Foundation/Blender 4.5/4.5/scripts/addons",
        "C:/Program Files/Blender Foundation/Blender 4.4/4.4/scripts/addons",
        
        # Linux paths  
        os.path.expanduser("~/.config/blender/4.5/scripts/addons"),
        os.path.expanduser("~/.config/blender/4.4/scripts/addons"),
        
        # macOS paths
        os.path.expanduser("~/Library/Application Support/Blender/4.5/scripts/addons"),
        os.path.expanduser("~/Library/Application Support/Blender/4.4/scripts/addons"),
    ]
    
    for path in potential_paths:
        if os.path.exists(path):
            return path
    
    return None

def install_stability_addon():
    """Install the stability addon to Blender"""
    
    print("🛡️  INSTALLING STABILITY ADDON")
    print("="*40)
    
    # Check if source file exists
    source_file = "enhanced_addon_stability.py"
    if not os.path.exists(source_file):
        print(f"❌ Source file {source_file} not found!")
        return False
    
    # Find Blender addon path
    addon_path = get_blender_addon_path()
    if not addon_path:
        print("❌ Could not find Blender addon directory!")
        print("\nManual installation required:")
        print("1. Open Blender")
        print("2. Go to Edit > Preferences > Add-ons")
        print("3. Click 'Install...'")
        print(f"4. Select: {os.path.abspath(source_file)}")
        print("5. Enable 'Blender MCP Enhanced - Stability'")
        return False
    
    print(f"📁 Found Blender addon directory: {addon_path}")
    
    # Create target filename
    target_file = os.path.join(addon_path, "blender_mcp_stability.py")
    
    try:
        # Copy the addon file
        shutil.copy2(source_file, target_file)
        print(f"✅ Copied {source_file} to {target_file}")
        
        print("\n🎯 INSTALLATION COMPLETE!")
        print("\nNext steps:")
        print("1. Open/Restart Blender")
        print("2. Go to Edit > Preferences > Add-ons")
        print("3. Search for 'Blender MCP Enhanced - Stability'")
        print("4. Enable the addon")
        print("5. Run the MCP socket listener from addon panel")
        
        return True
        
    except Exception as e:
        print(f"❌ Installation failed: {e}")
        return False

def create_installation_guide():
    """Create a text guide for manual installation"""
    
    guide_content = """
STABILITY ADDON INSTALLATION GUIDE
==================================

AUTOMATIC INSTALLATION:
1. Run: python install_stability_addon.py

MANUAL INSTALLATION:
1. Open Blender 4.5
2. Go to Edit > Preferences > Add-ons
3. Click "Install..." button
4. Navigate to: enhanced_addon_stability.py
5. Select and install the file
6. Search for "Blender MCP Enhanced - Stability"
7. Enable the checkbox next to the addon
8. Go to 3D Viewport > Sidebar (N key) > MCP Panel
9. Click "Start MCP Socket Listener"

VERIFICATION:
1. Socket should start on port 9876
2. Run: python test_stability_verification.py
3. If tests pass, stability addon is working!

TROUBLESHOOTING:
- If Blender crashes during installation: Use safe mode (blender --factory-startup)
- If addon doesn't appear: Check Blender console for errors
- If socket fails: Restart Blender and try again
- If tests fail: Check that addon is enabled and socket is running

The stability addon includes:
✅ Crash prevention mechanisms
✅ Rate limiting for operations
✅ Safe error handling
✅ Conservative delays between commands
✅ Stability monitoring
"""
    
    with open("INSTALLATION_GUIDE.txt", "w", encoding='utf-8') as f:
        f.write(guide_content)
    
    print("📋 Created INSTALLATION_GUIDE.txt")

if __name__ == "__main__":
    print("🚀 BLENDER MCP STABILITY SETUP")
    print("="*40)
    
    # Create installation guide
    create_installation_guide()
    
    # Try automatic installation
    success = install_stability_addon()
    
    if success:
        print("\n🎉 Ready to test stability!")
        print("   Next: python test_stability_verification.py")
    else:
        print("\n📖 See INSTALLATION_GUIDE.txt for manual steps")
