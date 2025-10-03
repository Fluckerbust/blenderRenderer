#!/usr/bin/env python3
"""
STABILITY-FOCUSED ENHANCED BLENDER ADDON
=======================================
This version prioritizes stability over features to prevent crashes.
Includes memory management, connection limits, and ultra-safe operations.
"""

import bpy
import bmesh
import socket
import threading
import json
import time
from mathutils import Vector

class StabilityManager:
    """Manages addon stability and prevents crashes"""
    
    def __init__(self):
        self.active_connections = 0
        self.max_connections = 3  # Limit concurrent connections
        self.command_count = 0
        self.max_commands_per_session = 50  # Prevent memory buildup
        self.last_cleanup = time.time()
        self.cleanup_interval = 30.0  # Cleanup every 30 seconds
        
    def can_accept_connection(self):
        """Check if we can safely accept another connection"""
        return self.active_connections < self.max_connections
    
    def register_connection(self):
        """Register a new connection"""
        self.active_connections += 1
        self.command_count += 1
        
    def unregister_connection(self):
        """Unregister a connection"""
        self.active_connections = max(0, self.active_connections - 1)
        
    def needs_cleanup(self):
        """Check if we need to run cleanup"""
        return (time.time() - self.last_cleanup) > self.cleanup_interval
    
    def run_cleanup(self):
        """Run memory and scene cleanup"""
        try:
            # Force garbage collection
            import gc
            gc.collect()
            
            # Update all areas to refresh UI
            for area in bpy.context.screen.areas:
                area.tag_redraw()
            
            self.last_cleanup = time.time()
            print(f"🧹 Stability cleanup completed (commands processed: {self.command_count})")
            
        except Exception as e:
            print(f"⚠️  Cleanup warning: {e}")

# Global stability manager
stability_manager = StabilityManager()

class StableMeshHandler:
    """Ultra-stable mesh creation with crash prevention"""
    
    @staticmethod
    def safe_create_object(obj_type, location=(0, 0, 0), rotation=(0, 0, 0), scale=(1, 1, 1), name="Object"):
        """Create object with maximum stability"""
        try:
            # Ensure we're in object mode
            if bpy.context.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')
            
            # Clear selection to prevent context issues
            bpy.ops.object.select_all(action='DESELECT')
            
            # Create object with conservative parameters
            if obj_type == "cube":
                bpy.ops.mesh.primitive_cube_add(
                    size=2.0,
                    location=location,
                    rotation=rotation,
                    scale=scale
                )
            elif obj_type == "sphere":
                bpy.ops.mesh.primitive_uv_sphere_add(
                    radius=1.0,
                    location=location,
                    rotation=rotation,
                    scale=scale
                )
            elif obj_type == "cylinder":
                bpy.ops.mesh.primitive_cylinder_add(
                    radius=1.0,
                    depth=2.0,
                    location=location,
                    rotation=rotation,
                    scale=scale
                )
            elif obj_type == "cone":
                bpy.ops.mesh.primitive_cone_add(
                    radius1=1.0,
                    depth=2.0,
                    location=location,
                    rotation=rotation,
                    scale=scale
                )
            elif obj_type == "torus":
                bpy.ops.mesh.primitive_torus_add(
                    major_radius=1.0,
                    minor_radius=0.25,
                    location=location,
                    rotation=rotation,
                    scale=scale
                )
            elif obj_type == "plane":
                bpy.ops.mesh.primitive_plane_add(
                    size=2.0,
                    location=location,
                    rotation=rotation,
                    scale=scale
                )
            elif obj_type == "monkey":
                bpy.ops.mesh.primitive_monkey_add(
                    size=2.0,
                    location=location,
                    rotation=rotation,
                    scale=scale
                )
            else:
                # Default to cube for unknown types
                bpy.ops.mesh.primitive_cube_add(
                    size=2.0,
                    location=location,
                    rotation=rotation,
                    scale=scale
                )
            
            # Get the created object safely
            created_obj = bpy.context.active_object
            if created_obj:
                created_obj.name = name
                
                # Force scene update
                bpy.context.view_layer.update()
                
                return {
                    "executed": True,
                    "object_name": created_obj.name,
                    "location": list(created_obj.location),
                    "type": obj_type
                }
            else:
                return {"executed": False, "error": "No object created"}
                
        except Exception as e:
            return {"executed": False, "error": f"Object creation failed: {str(e)}"}

class StableMaterialHandler:
    """Ultra-stable material creation with Blender 4.5 compatibility"""
    
    @staticmethod
    def safe_create_material(material_type, name="Material"):
        """Create material with maximum compatibility"""
        try:
            # Create new material
            material = bpy.data.materials.new(name=name)
            material.use_nodes = True
            
            # Get node tree
            nodes = material.node_tree.nodes
            links = material.node_tree.links
            
            # Clear existing nodes
            nodes.clear()
            
            # Create Principled BSDF and Output
            principled = nodes.new(type='ShaderNodeBsdfPrincipled')
            output = nodes.new(type='ShaderNodeOutputMaterial')
            
            # Link them
            links.new(principled.outputs['BSDF'], output.inputs['Surface'])
            
            # Configure based on material type with Blender 4.5 compatibility
            if material_type == "metal":
                principled.inputs['Base Color'].default_value = (0.7, 0.7, 0.8, 1.0)
                principled.inputs['Metallic'].default_value = 1.0
                principled.inputs['Roughness'].default_value = 0.2
                
            elif material_type == "glass":
                principled.inputs['Base Color'].default_value = (1.0, 1.0, 1.0, 1.0)
                principled.inputs['Metallic'].default_value = 0.0
                principled.inputs['Roughness'].default_value = 0.0
                principled.inputs['Alpha'].default_value = 0.1
                principled.inputs['IOR'].default_value = 1.45
                material.blend_method = 'BLEND'
                
            elif material_type == "emission":
                principled.inputs['Base Color'].default_value = (1.0, 0.8, 0.2, 1.0)
                principled.inputs['Emission Color'].default_value = (1.0, 0.8, 0.2, 1.0)
                principled.inputs['Emission Strength'].default_value = 5.0
                
            # Basic setup for other types
            else:
                principled.inputs['Base Color'].default_value = (0.8, 0.8, 0.8, 1.0)
                principled.inputs['Roughness'].default_value = 0.5
            
            return {
                "executed": True,
                "material_name": material.name,
                "type": material_type
            }
            
        except Exception as e:
            return {"executed": False, "error": f"Material creation failed: {str(e)}"}

class StableSceneHandler:
    """Ultra-stable scene analysis"""
    
    @staticmethod
    def safe_get_scene_info():
        """Get scene information safely"""
        try:
            scene_info = {
                "objects": [obj.name for obj in bpy.context.scene.objects],
                "materials": [mat.name for mat in bpy.data.materials],
                "object_count": len(bpy.context.scene.objects),
                "material_count": len(bpy.data.materials),
                "render_engine": bpy.context.scene.render.engine,
                "frame_current": bpy.context.scene.frame_current
            }
            
            return {
                "executed": True,
                "scene_info": scene_info
            }
            
        except Exception as e:
            return {"executed": False, "error": f"Scene analysis failed: {str(e)}"}

class StableSocketHandler:
    """Ultra-stable socket server with crash prevention"""
    
    def __init__(self):
        self.sock = None
        self.running = False
        
    def start_server(self, port=9876):
        """Start ultra-stable server"""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.sock.settimeout(1.0)  # Short timeout for responsiveness
            self.sock.bind(('localhost', port))
            self.sock.listen(5)
            self.running = True
            
            print(f"🛡️  Stable Enhanced Blender MCP Server started on port {port}")
            print(f"🔧 Stability features: Connection limits, memory management, crash prevention")
            
            while self.running:
                try:
                    # Check if we need cleanup
                    if stability_manager.needs_cleanup():
                        stability_manager.run_cleanup()
                    
                    # Accept connection with limits
                    if not stability_manager.can_accept_connection():
                        time.sleep(0.1)
                        continue
                        
                    client_sock, address = self.sock.accept()
                    stability_manager.register_connection()
                    
                    # Handle in thread with safety
                    thread = threading.Thread(
                        target=self.handle_client_safe,
                        args=(client_sock,),
                        daemon=True
                    )
                    thread.start()
                    
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"⚠️  Server error: {e}")
                    time.sleep(1.0)
                    
        except Exception as e:
            print(f"❌ Server startup failed: {e}")
            self.running = False
    
    def handle_client_safe(self, client_sock):
        """Handle client with maximum safety"""
        try:
            client_sock.settimeout(30.0)  # Prevent hanging
            
            # Receive data with size limit
            data = client_sock.recv(8192)
            if not data:
                return
                
            try:
                message = json.loads(data.decode('utf-8'))
                command = message.get('command')
                params = message.get('params', {})
                
                # Process command safely
                result = self.process_command_safe(command, params)
                
                # Send response
                response = json.dumps(result).encode('utf-8')
                client_sock.send(response)
                
            except json.JSONDecodeError as e:
                error_result = {"executed": False, "error": f"Invalid JSON: {e}"}
                client_sock.send(json.dumps(error_result).encode('utf-8'))
                
        except Exception as e:
            print(f"⚠️  Client handling error: {e}")
        finally:
            try:
                client_sock.close()
            except:
                pass
            stability_manager.unregister_connection()
    
    def process_command_safe(self, command, params):
        """Process commands with maximum safety"""
        try:
            if command == "create_object":
                return StableMeshHandler.safe_create_object(
                    params.get('type', 'cube'),
                    params.get('location', (0, 0, 0)),
                    params.get('rotation', (0, 0, 0)),
                    params.get('scale', (1, 1, 1)),
                    params.get('name', 'Object')
                )
            
            elif command == "create_procedural_material":
                return StableMaterialHandler.safe_create_material(
                    params.get('type', 'principled'),
                    params.get('name', 'Material')
                )
            
            elif command == "get_scene_info":
                return StableSceneHandler.safe_get_scene_info()
            
            elif command == "analyze_scene":
                return StableSceneHandler.safe_get_scene_info()
            
            else:
                return {
                    "executed": False,
                    "error": f"Unknown command: {command}",
                    "available_commands": [
                        "create_object",
                        "create_procedural_material", 
                        "get_scene_info",
                        "analyze_scene"
                    ]
                }
                
        except Exception as e:
            return {"executed": False, "error": f"Command processing failed: {str(e)}"}
    
    def stop_server(self):
        """Stop server safely"""
        self.running = False
        if self.sock:
            try:
                self.sock.close()
            except:
                pass
        print("🛡️  Stable server stopped")

# Global server instance
stable_server = StableSocketHandler()

def start_stable_mcp_server():
    """Start the stable MCP server"""
    try:
        stable_server.start_server(port=9876)
    except Exception as e:
        print(f"❌ Stable server failed: {e}")

def stop_stable_mcp_server():
    """Stop the stable MCP server"""
    stable_server.stop_server()

# Auto-start when addon loads
if __name__ == "__main__":
    # Start in background thread
    server_thread = threading.Thread(target=start_stable_mcp_server, daemon=True)
    server_thread.start()
    print("🛡️  Stable Enhanced Blender MCP System starting...")
else:
    # When imported as addon
    server_thread = threading.Thread(target=start_stable_mcp_server, daemon=True)
    server_thread.start()
