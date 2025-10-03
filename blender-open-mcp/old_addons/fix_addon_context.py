#!/usr/bin/env python3
"""
Quick fix script to replace all bpy.context.object with bpy.context.scene.objects[-1]
in the enhanced addon
"""

def fix_addon():
    with open('enhanced_addon.py', 'r') as f:
        content = f.read()
    
    # Replace all instances
    content = content.replace('bpy.context.object', 'bpy.context.scene.objects[-1]')
    content = content.replace('bpy.context.active_object', 'bpy.context.scene.objects[-1]')
    
    # Write back
    with open('enhanced_addon_fixed.py', 'w') as f:
        f.write(content)
    
    print("Fixed addon saved as enhanced_addon_fixed.py")

if __name__ == "__main__":
    fix_addon()
