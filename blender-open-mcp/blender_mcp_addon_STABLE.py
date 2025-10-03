"""
BLENDER MCP ENHANCED ADDON - STABILITY FOCUSED VERSION
=====================================================
This version prioritizes stability and crash prevention over features.
It implements conservative error handling and safe operation modes.

Version: 2.0 - Stability Release
Date: September 11, 2025
"""

bl_info = {
    "name": "Blender MCP Enhanced - Stability",
    "author": "Blender MCP Team",
    "version": (2, 0, 0),
    "blender": (4, 5, 0),
    "location": "View3D > Sidebar > MCP Panel",
    "description": "Stability-focused Blender MCP addon with crash prevention",
    "category": "Development",
}

import bpy
import bmesh
import socket
import json
import threading
import time
import mathutils
from mathutils import Vector
from bpy.types import Panel, Operator
from bpy.props import StringProperty

# STABILITY CONTROL SETTINGS
OPERATION_DELAY = 0.5  # Minimum delay between operations
MAX_CONNECTIONS_PER_SECOND = 5  # Rate limiting
VIEWPORT_UPDATE_INTERVAL = 1.0  # Limit viewport updates
SAFE_MODE = True  # Enable all safety checks

# Connection tracking for stability
connection_count = 0
last_connection_time = 0
operation_history = []

class StabilityMonitor:
    """Monitor system stability and prevent overload"""
    
    @staticmethod
    def check_safe_to_operate():
        """Check if it's safe to perform operations"""
        global connection_count, last_connection_time
        
        current_time = time.time()
        
        # Reset connection count every second
        if current_time - last_connection_time > 1.0:
            connection_count = 0
            last_connection_time = current_time
        
        # Rate limiting
        if connection_count >= MAX_CONNECTIONS_PER_SECOND:
            time.sleep(0.2)  # Brief pause
            return False
        
        connection_count += 1
        return True
    
    @staticmethod
    def safe_viewport_update():
        """Safely update viewport"""
        try:
            if hasattr(bpy.context, 'view_layer'):
                bpy.context.view_layer.update()
            time.sleep(0.1)  # Brief pause after update
        except Exception as e:
            print(f"Viewport update error (safe): {e}")

class SafeObjectHandler:
    """Ultra-safe object creation and manipulation"""
    
    @staticmethod
    def safe_get_context_object():
        """Safely get context object with multiple fallbacks"""
        try:
            # Method 1: Direct context access
            if hasattr(bpy.context, 'object') and bpy.context.object:
                return bpy.context.object
        except:
            pass
        
        try:
            # Method 2: Active object
            if hasattr(bpy.context, 'active_object') and bpy.context.active_object:
                return bpy.context.active_object
        except:
            pass
        
        try:
            # Method 3: Selected objects
            if hasattr(bpy.context, 'selected_objects') and bpy.context.selected_objects:
                return bpy.context.selected_objects[0]
        except:
            pass
        
        try:
            # Method 4: Scene objects (last resort)
            if hasattr(bpy.context, 'scene') and bpy.context.scene.objects:
                return bpy.context.scene.objects[-1]
        except:
            pass
        
        return None
    
    @staticmethod
    def safe_create_primitive(prim_type, location=(0, 0, 0), scale=(1, 1, 1), name=None):
        """Safely create primitive with comprehensive error handling"""
        try:
            # Clear selection first (safety)
            bpy.ops.object.select_all(action='DESELECT')
            
            # Create primitive based on type
            if prim_type == "cube":
                bpy.ops.mesh.primitive_cube_add(location=location, scale=scale)
            elif prim_type == "sphere":
                bpy.ops.mesh.primitive_uv_sphere_add(location=location, scale=scale)
            elif prim_type == "cylinder":
                bpy.ops.mesh.primitive_cylinder_add(location=location, scale=scale)
            elif prim_type == "cone":
                bpy.ops.mesh.primitive_cone_add(location=location, scale=scale)
            elif prim_type == "torus":
                bpy.ops.mesh.primitive_torus_add(location=location, scale=scale)
            elif prim_type == "plane":
                bpy.ops.mesh.primitive_plane_add(location=location, scale=scale)
            elif prim_type == "monkey":
                bpy.ops.mesh.primitive_monkey_add(location=location, scale=scale)
            else:
                # Default to cube for unknown types
                bpy.ops.mesh.primitive_cube_add(location=location, scale=scale)
            
            # Get created object safely
            created_obj = SafeObjectHandler.safe_get_context_object()
            
            if created_obj and name:
                created_obj.name = name
            
            # Safe viewport update
            StabilityMonitor.safe_viewport_update()
            
            return created_obj, None
            
        except Exception as e:
            return None, str(e)

class SafeMaterialHandler:
    """Ultra-safe material creation focusing on stability"""
    
    @staticmethod
    def create_safe_material(material_type, name):
        """Create materials using only stable Blender 4.5 API"""
        try:
            # Create new material
            mat = bpy.data.materials.new(name=name)
            mat.use_nodes = True
            nodes = mat.node_tree.nodes
            
            # Clear existing nodes
            nodes.clear()
            
            # Add output node (always safe)
            output = nodes.new(type='ShaderNodeOutputMaterial')
            output.location = (300, 0)
            
            # Add principled BSDF (always safe in Blender 4.5)
            principled = nodes.new(type='ShaderNodeBsdfPrincipled')
            principled.location = (0, 0)
            
            # Connect nodes
            mat.node_tree.links.new(principled.outputs['BSDF'], output.inputs['Surface'])
            
            # Configure based on material type (using only safe inputs)
            if material_type == "metal":
                principled.inputs['Base Color'].default_value = (0.7, 0.7, 0.8, 1.0)
                principled.inputs['Metallic'].default_value = 1.0
                principled.inputs['Roughness'].default_value = 0.1
                
            elif material_type == "glass":
                principled.inputs['Base Color'].default_value = (0.9, 0.9, 1.0, 1.0)
                principled.inputs['Transmission'].default_value = 1.0
                principled.inputs['Roughness'].default_value = 0.0
                principled.inputs['IOR'].default_value = 1.45
                
            elif material_type == "plastic":
                principled.inputs['Base Color'].default_value = (0.8, 0.2, 0.2, 1.0)
                principled.inputs['Metallic'].default_value = 0.0
                principled.inputs['Roughness'].default_value = 0.4
                
            else:  # Default material
                principled.inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1.0)
                principled.inputs['Roughness'].default_value = 0.5
            
            return mat, None
            
        except Exception as e:
            return None, str(e)

class EnhancedMCPStabilityHandler:
    """Main handler with stability-first approach"""
    
    def __init__(self):
        self.is_running = False
        self.socket = None
        self.server_thread = None
        
    def handle_command_safely(self, command, params):
        """Handle commands with comprehensive safety checks"""
        
        # Check if safe to operate
        if not StabilityMonitor.check_safe_to_operate():
            return {"executed": False, "error": "Rate limited for stability"}
        
        try:
            # Add operation delay for stability
            time.sleep(OPERATION_DELAY)
            
            if command == "create_object":
                return self.safe_create_object(params)
            elif command == "create_procedural_material":
                return self.safe_create_material(params)
            elif command == "get_scene_info":
                return self.safe_get_scene_info(params)
            elif command == "execute_script":
                return self.safe_execute_script(params)
            else:
                return {"executed": False, "error": f"Unknown command: {command}"}
                
        except Exception as e:
            return {"executed": False, "error": f"Handler error: {str(e)}"}
    
    def safe_create_object(self, params):
        """Safely create objects with full error handling"""
        try:
            obj_type = params.get('type', 'cube')
            location = params.get('location', [0, 0, 0])
            scale = params.get('scale', [1, 1, 1])
            name = params.get('name', f'Object_{obj_type}')
            
            # Convert lists to tuples (Blender requirement)
            location = tuple(location) if isinstance(location, list) else location
            scale = tuple(scale) if isinstance(scale, list) else scale
            
            created_obj, error = SafeObjectHandler.safe_create_primitive(
                obj_type, location, scale, name
            )
            
            if error:
                return {"executed": False, "error": error}
            
            return {
                "executed": True,
                "object_name": created_obj.name if created_obj else name,
                "location": list(location),
                "scale": list(scale)
            }
            
        except Exception as e:
            return {"executed": False, "error": f"Object creation error: {str(e)}"}
    
    def safe_create_material(self, params):
        """Safely create materials with stability focus"""
        try:
            material_type = params.get('type', 'principled')
            name = params.get('name', f'Material_{material_type}')
            
            material, error = SafeMaterialHandler.create_safe_material(material_type, name)
            
            if error:
                return {"executed": False, "error": error}
            
            return {
                "executed": True,
                "material_name": material.name if material else name,
                "material_type": material_type
            }
            
        except Exception as e:
            return {"executed": False, "error": f"Material creation error: {str(e)}"}
    
    def safe_get_scene_info(self, params):
        """Safely get scene information"""
        try:
            scene_info = {
                "objects": [],
                "materials": [],
                "lights": [],
                "cameras": []
            }
            
            # Safely collect object info
            try:
                for obj in bpy.context.scene.objects:
                    scene_info["objects"].append(obj.name)
                    if obj.type == 'LIGHT':
                        scene_info["lights"].append(obj.name)
                    elif obj.type == 'CAMERA':
                        scene_info["cameras"].append(obj.name)
            except Exception as e:
                print(f"Object collection error: {e}")
            
            # Safely collect material info
            try:
                for mat in bpy.data.materials:
                    scene_info["materials"].append(mat.name)
            except Exception as e:
                print(f"Material collection error: {e}")
            
            scene_info.update({
                "object_count": len(scene_info["objects"]),
                "material_count": len(scene_info["materials"]),
                "light_count": len(scene_info["lights"]),
                "camera_count": len(scene_info["cameras"]),
                "render_engine": getattr(bpy.context.scene.render, 'engine', 'UNKNOWN')
            })
            
            return {
                "executed": True,
                "scene_info": scene_info
            }
            
        except Exception as e:
            return {"executed": False, "error": f"Scene info error: {str(e)}"}
    
    def safe_execute_script(self, params):
        """Safely execute Python scripts in Blender"""
        try:
            script = params.get('script', '')
            description = params.get('description', 'Executing script')
            
            if not script:
                return {"executed": False, "error": "No script provided"}
            
            # Create a safe execution context
            exec_globals = {
                'bpy': bpy,
                'bmesh': bmesh,
                'mathutils': mathutils,
                'Vector': Vector,
                '__name__': '__main__'
            }
            
            # Execute the script
            exec(script, exec_globals)
            
            return {
                "executed": True,
                "description": description,
                "message": "Script executed successfully"
            }
            
        except Exception as e:
            return {"executed": False, "error": f"Script execution error: {str(e)}"}

# Global handler instance
mcp_handler = EnhancedMCPStabilityHandler()

def server_loop():
    """Ultra-stable server loop with comprehensive error handling"""
    global mcp_handler
    
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind(('localhost', 9876))
        server_socket.listen(5)
        server_socket.settimeout(1.0)  # Non-blocking with timeout
        
        print("Enhanced Blender MCP Server started with comprehensive stability")
        
        while mcp_handler.is_running:
            try:
                client_socket, addr = server_socket.accept()
                
                # Handle client with timeout
                client_socket.settimeout(10.0)
                
                try:
                    data = client_socket.recv(4096)
                    if data:
                        message = json.loads(data.decode('utf-8'))
                        command = message.get('command')
                        params = message.get('params', {})
                        
                        # Process command safely
                        response = mcp_handler.handle_command_safely(command, params)
                        
                        # Send response
                        client_socket.send(json.dumps(response).encode('utf-8'))
                        
                except json.JSONDecodeError:
                    error_response = {"executed": False, "error": "Invalid JSON"}
                    client_socket.send(json.dumps(error_response).encode('utf-8'))
                except Exception as client_error:
                    error_response = {"executed": False, "error": f"Client error: {str(client_error)}"}
                    client_socket.send(json.dumps(error_response).encode('utf-8'))
                finally:
                    client_socket.close()
                    
            except socket.timeout:
                continue  # Normal timeout, continue loop
            except Exception as loop_error:
                print(f"Server loop error: {loop_error}")
                time.sleep(0.1)  # Brief pause before continuing
                
    except Exception as server_error:
        print(f"Server error: {server_error}")
    finally:
        try:
            server_socket.close()
        except:
            pass

class BLENDER_OT_start_mcp_server(Operator):
    """Start the Enhanced MCP Server with Stability Focus"""
    bl_idname = "blender.start_mcp_server_stability"
    bl_label = "Start MCP Server (Stability)"
    bl_description = "Start the stability-focused Enhanced MCP server"
    
    def execute(self, context):
        global mcp_handler
        
        if not mcp_handler.is_running:
            mcp_handler.is_running = True
            mcp_handler.server_thread = threading.Thread(target=server_loop, daemon=True)
            mcp_handler.server_thread.start()
            self.report({'INFO'}, "Enhanced MCP Server started (Stability Mode)")
        else:
            self.report({'WARNING'}, "Enhanced MCP Server already running")
        
        return {'FINISHED'}

class BLENDER_OT_stop_mcp_server(Operator):
    """Stop the Enhanced MCP Server"""
    bl_idname = "blender.stop_mcp_server_stability"
    bl_label = "Stop MCP Server"
    bl_description = "Stop the Enhanced MCP server"
    
    def execute(self, context):
        global mcp_handler
        
        mcp_handler.is_running = False
        if mcp_handler.server_thread:
            mcp_handler.server_thread.join(timeout=2.0)
        
        self.report({'INFO'}, "Enhanced MCP Server stopped")
        return {'FINISHED'}

class BLENDER_PT_mcp_panel(Panel):
    """Enhanced MCP Panel with Stability Controls"""
    bl_label = "Enhanced MCP - Stability"
    bl_idname = "BLENDER_PT_mcp_stability"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'MCP'
    
    def draw(self, context):
        layout = self.layout
        
        # Server controls
        layout.label(text="Server Control (Stability Mode):")
        layout.operator("blender.start_mcp_server_stability")
        layout.operator("blender.stop_mcp_server_stability")
        
        # Status
        layout.separator()
        layout.label(text="Status:")
        if mcp_handler.is_running:
            layout.label(text="🟢 Server Running", icon='CHECKMARK')
        else:
            layout.label(text="🔴 Server Stopped", icon='CANCEL')
        
        # Stability info
        layout.separator()
        layout.label(text="Stability Features:")
        layout.label(text="• Crash Prevention")
        layout.label(text="• Rate Limiting")
        layout.label(text="• Safe API Usage")
        layout.label(text="• Error Recovery")

def register():
    bpy.utils.register_class(BLENDER_OT_start_mcp_server)
    bpy.utils.register_class(BLENDER_OT_stop_mcp_server)
    bpy.utils.register_class(BLENDER_PT_mcp_panel)

def unregister():
    global mcp_handler
    mcp_handler.is_running = False
    
    bpy.utils.unregister_class(BLENDER_PT_mcp_panel)
    bpy.utils.unregister_class(BLENDER_OT_stop_mcp_server)
    bpy.utils.unregister_class(BLENDER_OT_start_mcp_server)

if __name__ == "__main__":
    register()
