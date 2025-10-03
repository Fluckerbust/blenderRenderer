import bpy
import bmesh
import socket
import threading
import json
import mathutils
import math
from mathutils import Vector, Euler
import traceback
import time

bl_info = {
    "name": "Blender MCP Enhanced",
    "author": "BlenderMCP",
    "version": (0, 3),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > BlenderMCP",
    "description": "Enhanced Blender MCP with comprehensive AI-powered object creation",
    "category": "Interface",
}

# Enhanced Blender MCP Server with comprehensive object creation capabilities
class BlenderMCPServer:
    def __init__(self, port=9876):
        self.port = port
        self.server_socket = None
        self.running = False
        self.handlers = {
            'create_object': self.create_object,
            'create_tree': self.create_tree,
            'create_building': self.create_building,
            'create_vehicle': self.create_vehicle,
            'create_organic': self.create_organic,
            'create_furniture': self.create_furniture,
            'create_landscape': self.create_landscape,
            'smart_create': self.smart_create,  # AI-powered creation
            'get_scene_info': self.get_scene_info,  # Scene information
        }
        
    def start_server(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind(('localhost', self.port))
            self.server_socket.listen(5)
            self.running = True
            
            print(f"Blender MCP Server started on port {self.port}")
            
            while self.running:
                try:
                    client_socket, address = self.server_socket.accept()
                    print(f"Connection from {address}")
                    
                    thread = threading.Thread(target=self.handle_client, args=(client_socket,))
                    thread.daemon = True
                    thread.start()
                    
                except socket.error:
                    if self.running:
                        print("Socket error occurred")
                    break
                    
        except Exception as e:
            print(f"Server error: {e}")
        finally:
            self.stop_server()
    
    def handle_client(self, client_socket):
        try:
            while self.running:
                data = client_socket.recv(1024)
                if not data:
                    break
                
                try:
                    message = json.loads(data.decode('utf-8'))
                    print(f"Received command: {message.get('command', 'unknown')}")
                    
                    # Add small delay to prevent overwhelming Blender
                    time.sleep(0.1)
                    
                    response = self.execute_command(message)
                    
                    response_json = json.dumps(response)
                    client_socket.send(response_json.encode('utf-8'))
                    
                    # Add delay after processing
                    time.sleep(0.1)
                    
                except json.JSONDecodeError:
                    error_response = {"error": "Invalid JSON", "executed": False}
                    client_socket.send(json.dumps(error_response).encode('utf-8'))
                except Exception as e:
                    error_response = {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
                    client_socket.send(json.dumps(error_response).encode('utf-8'))
                    
        except Exception as e:
            print(f"Client handling error: {e}")
        finally:
            client_socket.close()
    
    def execute_command(self, message):
        command = message.get('command')
        params = message.get('params', {})
        
        if command in self.handlers:
            return self.handlers[command](params)
        else:
            return {"error": f"Unknown command: {command}", "executed": False}
    
    def create_object(self, params):
        """Enhanced object creation with comprehensive primitive support"""
        obj_type = params.get('type', 'cube').lower()
        location = params.get('location', [0, 0, 0])
        rotation = params.get('rotation', [0, 0, 0])
        scale = params.get('scale', [1, 1, 1])
        name = params.get('name', f'Object_{obj_type}')
        
        # Convert to Blender types
        loc = Vector(location)
        rot = Euler(rotation, 'XYZ')
        scl = Vector(scale)
        
        try:
            # Select appropriate primitive creation method
            if obj_type == 'cube':
                size = params.get('size', 2.0)
                bpy.ops.mesh.primitive_cube_add(size=size, location=loc, rotation=rot)
            elif obj_type in ['sphere', 'uv_sphere']:
                segments = params.get('segments', 32)
                rings = params.get('rings', 16)
                radius = params.get('radius', 1.0)
                bpy.ops.mesh.primitive_uv_sphere_add(
                    segments=segments, ring_count=rings, radius=radius,
                    location=loc, rotation=rot
                )
            elif obj_type == 'icosphere':
                subdivisions = params.get('subdivisions', 2)
                radius = params.get('radius', 1.0)
                bpy.ops.mesh.primitive_ico_sphere_add(
                    subdivisions=subdivisions, radius=radius,
                    location=loc, rotation=rot
                )
            elif obj_type == 'cylinder':
                vertices = params.get('vertices', 32)
                radius = params.get('radius', 1.0)
                depth = params.get('depth', 2.0)
                bpy.ops.mesh.primitive_cylinder_add(
                    vertices=vertices, radius=radius, depth=depth,
                    location=loc, rotation=rot
                )
            elif obj_type == 'cone':
                vertices = params.get('vertices', 32)
                radius1 = params.get('radius1', 1.0)
                radius2 = params.get('radius2', 0.0)
                depth = params.get('depth', 2.0)
                bpy.ops.mesh.primitive_cone_add(
                    vertices=vertices, radius1=radius1, radius2=radius2, depth=depth,
                    location=loc, rotation=rot
                )
            elif obj_type == 'torus':
                major_segments = params.get('major_segments', 48)
                minor_segments = params.get('minor_segments', 12)
                major_radius = params.get('major_radius', 1.0)
                minor_radius = params.get('minor_radius', 0.25)
                bpy.ops.mesh.primitive_torus_add(
                    major_segments=major_segments, minor_segments=minor_segments,
                    major_radius=major_radius, minor_radius=minor_radius,
                    location=loc, rotation=rot
                )
            elif obj_type == 'plane':
                size = params.get('size', 2.0)
                bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
            elif obj_type == 'grid':
                x_subdivisions = params.get('x_subdivisions', 10)
                y_subdivisions = params.get('y_subdivisions', 10)
                size = params.get('size', 2.0)
                bpy.ops.mesh.primitive_grid_add(
                    x_subdivisions=x_subdivisions, y_subdivisions=y_subdivisions,
                    size=size, location=loc, rotation=rot
                )
            elif obj_type == 'circle':
                vertices = params.get('vertices', 32)
                radius = params.get('radius', 1.0)
                fill_type = params.get('fill_type', 'NOTHING')
                bpy.ops.mesh.primitive_circle_add(
                    vertices=vertices, radius=radius, fill_type=fill_type,
                    location=loc, rotation=rot
                )
            elif obj_type == 'monkey':
                size = params.get('size', 2.0)
                bpy.ops.mesh.primitive_monkey_add(size=size, location=loc, rotation=rot)
            else:
                return {"error": f"Unknown object type: {obj_type}", "executed": False}
            
            # Get the created object and rename it
            obj = bpy.context.scene.objects[-1]  # Last added object
            if obj:
                obj.name = name
                obj.scale = scl
                
                # Apply materials if specified
                material_name = params.get('material')
                if material_name:
                    self.apply_material(obj, material_name)
                
                # Apply modifiers if specified
                modifiers = params.get('modifiers', [])
                for modifier_data in modifiers:
                    self.apply_modifier(obj, modifier_data)
            
            return {
                "message": f"Created {obj_type} at {location}",
                "object_name": name,
                "executed": True
            }
            
        except Exception as e:
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def create_tree(self, params):
        """Create various types of trees with realistic branching"""
        tree_type = params.get('type', 'basic').lower()
        location = params.get('location', [0, 0, 0])
        height = params.get('height', 5.0)
        trunk_radius = params.get('trunk_radius', 0.3)
        crown_radius = params.get('crown_radius', 2.0)
        
        try:
            # Create trunk (cylinder)
            trunk_height = height * 0.4
            bpy.ops.mesh.primitive_cylinder_add(
                radius=trunk_radius,
                depth=trunk_height,
                location=(location[0], location[1], location[2] + trunk_height/2)
            )
            # Get the trunk object by finding the last created object
            trunk = bpy.context.scene.objects[-1]  # Last added object
            trunk.name = "Tree_Trunk"
            
            # Create crown based on tree type
            crown_location = (location[0], location[1], location[2] + trunk_height + crown_radius*0.7)
            
            if tree_type == 'pine':
                # Pine tree with cone crown
                bpy.ops.mesh.primitive_cone_add(
                    radius1=crown_radius,
                    radius2=crown_radius*0.1,
                    depth=height*0.8,
                    location=crown_location
                )
            elif tree_type == 'oak':
                # Oak tree with sphere crown
                bpy.ops.mesh.primitive_ico_sphere_add(
                    subdivisions=3,
                    radius=crown_radius,
                    location=crown_location
                )
            elif tree_type == 'palm':
                # Palm tree with multiple leaves
                for i in range(8):
                    angle = (i / 8) * 2 * math.pi
                    leaf_x = location[0] + crown_radius * 0.5 * math.cos(angle)
                    leaf_y = location[1] + crown_radius * 0.5 * math.sin(angle)
                    leaf_z = location[2] + height * 0.9
                    
                    bpy.ops.mesh.primitive_plane_add(
                        size=crown_radius,
                        location=(leaf_x, leaf_y, leaf_z),
                        rotation=(0, 0, angle)
                    )
                    leaf = bpy.context.scene.objects[-1]  # Last added object
                    leaf.name = f"Palm_Leaf_{i}"
            else:
                # Default spherical crown
                bpy.ops.mesh.primitive_ico_sphere_add(
                    subdivisions=2,
                    radius=crown_radius,
                    location=crown_location
                )
            
            crown = bpy.context.scene.objects[-1]  # Last added object
            crown.name = "Tree_Crown"
            
            return {
                "message": f"Created {tree_type} tree at {location}",
                "executed": True,
                "trunk": trunk.name,
                "crown": crown.name
            }
            
        except Exception as e:
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def smart_create(self, params):
        """AI-powered object creation based on natural language description"""
        description = params.get('description', '').lower()
        location = params.get('location', [0, 0, 0])
        scale_factor = params.get('scale', 1.0)
        
        try:
            # Analyze description and determine object type and properties
            if any(word in description for word in ['tree', 'pine', 'oak', 'palm', 'forest']):
                tree_type = 'pine' if 'pine' in description else 'oak' if 'oak' in description else 'palm' if 'palm' in description else 'basic'
                return self.create_tree({
                    'type': tree_type,
                    'location': location,
                    'height': 5.0 * scale_factor
                })
            
            elif any(word in description for word in ['house', 'building', 'structure', 'home']):
                return self.create_building({
                    'type': 'house',
                    'location': location,
                    'scale': scale_factor
                })
            
            elif any(word in description for word in ['car', 'vehicle', 'truck', 'bike']):
                vehicle_type = 'car' if 'car' in description else 'truck' if 'truck' in description else 'bike'
                return self.create_vehicle({
                    'type': vehicle_type,
                    'location': location,
                    'scale': scale_factor
                })
            
            elif any(word in description for word in ['chair', 'table', 'furniture', 'desk']):
                furniture_type = 'chair' if 'chair' in description else 'table' if 'table' in description else 'desk'
                return self.create_furniture({
                    'type': furniture_type,
                    'location': location,
                    'scale': scale_factor
                })
            
            elif any(word in description for word in ['landscape', 'terrain', 'mountain', 'hill']):
                return self.create_landscape({
                    'type': 'terrain',
                    'location': location,
                    'scale': scale_factor
                })
            
            elif any(word in description for word in ['sphere', 'ball', 'globe']):
                return self.create_object({
                    'type': 'sphere',
                    'location': location,
                    'scale': [scale_factor] * 3
                })
            
            elif any(word in description for word in ['cube', 'box', 'block']):
                return self.create_object({
                    'type': 'cube',
                    'location': location,
                    'scale': [scale_factor] * 3
                })
            
            elif any(word in description for word in ['cylinder', 'tube', 'pipe']):
                return self.create_object({
                    'type': 'cylinder',
                    'location': location,
                    'scale': [scale_factor] * 3
                })
            
            else:
                # Default to cube if no specific object is identified
                return self.create_object({
                    'type': 'cube',
                    'location': location,
                    'scale': [scale_factor] * 3,
                    'name': f"Smart_Object_{description.replace(' ', '_')}"
                })
                
        except Exception as e:
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def create_building(self, params):
        """Create simple building structures"""
        building_type = params.get('type', 'house').lower()
        location = params.get('location', [0, 0, 0])
        scale = params.get('scale', 1.0)
        
        try:
            if building_type == 'house':
                # Create main structure
                bpy.ops.mesh.primitive_cube_add(
                    size=4.0 * scale,
                    location=(location[0], location[1], location[2] + 2.0 * scale)
                )
                house = bpy.context.scene.objects[-1]  # Last added object
                house.name = "House_Main"
                
                # Create roof
                bpy.ops.mesh.primitive_cone_add(
                    radius1=3.0 * scale,
                    radius2=0.5 * scale,
                    depth=2.0 * scale,
                    location=(location[0], location[1], location[2] + 5.0 * scale)
                )
                roof = bpy.context.scene.objects[-1]  # Last added object
                roof.name = "House_Roof"
                
                return {
                    "message": f"Created house at {location}",
                    "executed": True,
                    "main": house.name,
                    "roof": roof.name
                }
                
        except Exception as e:
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def create_vehicle(self, params):
        """Create simple vehicle structures"""
        vehicle_type = params.get('type', 'car').lower()
        location = params.get('location', [0, 0, 0])
        scale = params.get('scale', 1.0)
        
        try:
            if vehicle_type == 'car':
                # Create car body
                bpy.ops.mesh.primitive_cube_add(
                    size=2.0 * scale,
                    location=(location[0], location[1], location[2] + 0.5 * scale)
                )
                body = bpy.context.scene.objects[-1]  # Last added object
                body.name = "Car_Body"
                body.scale = (2.0, 1.0, 0.5)
                
                # Create wheels
                wheel_positions = [
                    (location[0] + 1.5 * scale, location[1] + 0.8 * scale, location[2]),
                    (location[0] - 1.5 * scale, location[1] + 0.8 * scale, location[2]),
                    (location[0] + 1.5 * scale, location[1] - 0.8 * scale, location[2]),
                    (location[0] - 1.5 * scale, location[1] - 0.8 * scale, location[2])
                ]
                
                for i, wheel_pos in enumerate(wheel_positions):
                    bpy.ops.mesh.primitive_cylinder_add(
                        radius=0.5 * scale,
                        depth=0.3 * scale,
                        location=wheel_pos,
                        rotation=(1.5708, 0, 0)  # 90 degrees around X
                    )
                    wheel = bpy.context.scene.objects[-1]  # Last added object
                    wheel.name = f"Car_Wheel_{i}"
                
                return {
                    "message": f"Created car at {location}",
                    "executed": True,
                    "body": body.name
                }
                
        except Exception as e:
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def create_furniture(self, params):
        """Create simple furniture pieces"""
        furniture_type = params.get('type', 'chair').lower()
        location = params.get('location', [0, 0, 0])
        scale = params.get('scale', 1.0)
        
        try:
            if furniture_type == 'chair':
                # Create seat
                bpy.ops.mesh.primitive_cube_add(
                    size=1.0 * scale,
                    location=(location[0], location[1], location[2] + 0.5 * scale)
                )
                seat = bpy.context.scene.objects[-1]  # Last added object
                seat.name = "Chair_Seat"
                seat.scale = (1.0, 1.0, 0.1)
                
                # Create backrest
                bpy.ops.mesh.primitive_cube_add(
                    size=1.0 * scale,
                    location=(location[0], location[1] + 0.45 * scale, location[2] + 1.0 * scale)
                )
                backrest = bpy.context.scene.objects[-1]  # Last added object
                backrest.name = "Chair_Backrest"
                backrest.scale = (1.0, 0.1, 1.0)
                
                # Create legs
                leg_positions = [
                    (location[0] + 0.4 * scale, location[1] + 0.4 * scale, location[2]),
                    (location[0] - 0.4 * scale, location[1] + 0.4 * scale, location[2]),
                    (location[0] + 0.4 * scale, location[1] - 0.4 * scale, location[2]),
                    (location[0] - 0.4 * scale, location[1] - 0.4 * scale, location[2])
                ]
                
                for i, leg_pos in enumerate(leg_positions):
                    bpy.ops.mesh.primitive_cylinder_add(
                        radius=0.05 * scale,
                        depth=1.0 * scale,
                        location=leg_pos
                    )
                    leg = bpy.context.scene.objects[-1]  # Last added object
                    leg.name = f"Chair_Leg_{i}"
                
                return {
                    "message": f"Created chair at {location}",
                    "executed": True,
                    "seat": seat.name,
                    "backrest": backrest.name
                }
                
        except Exception as e:
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def create_landscape(self, params):
        """Create landscape elements"""
        landscape_type = params.get('type', 'terrain').lower()
        location = params.get('location', [0, 0, 0])
        scale = params.get('scale', 1.0)
        
        try:
            if landscape_type == 'terrain':
                # Create terrain using grid with subdivision
                bpy.ops.mesh.primitive_grid_add(
                    x_subdivisions=20,
                    y_subdivisions=20,
                    size=10.0 * scale,
                    location=location
                )
                terrain = bpy.context.scene.objects[-1]  # Last added object
                terrain.name = "Terrain"
                
                # Apply displacement for realistic terrain
                bpy.ops.object.modifier_add(type='DISPLACE')
                terrain.modifiers["Displace"].strength = 2.0 * scale
                
                return {
                    "message": f"Created terrain at {location}",
                    "executed": True,
                    "terrain": terrain.name
                }
                
        except Exception as e:
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def create_organic(self, params):
        """Create organic shapes using metaballs or subdivision surfaces"""
        organic_type = params.get('type', 'blob').lower()
        location = params.get('location', [0, 0, 0])
        scale = params.get('scale', 1.0)
        
        try:
            if organic_type == 'blob':
                # Create metaball
                bpy.ops.object.metaball_add(
                    type='BALL',
                    radius=2.0 * scale,
                    location=location
                )
                blob = bpy.context.scene.objects[-1]  # Last added object
                blob.name = "Organic_Blob"
                
                return {
                    "message": f"Created organic blob at {location}",
                    "executed": True,
                    "blob": blob.name
                }
                
        except Exception as e:
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def apply_material(self, obj, material_name):
        """Apply material to object"""
        material = bpy.data.materials.get(material_name)
        if not material:
            material = bpy.data.materials.new(name=material_name)
            material.use_nodes = True
        
        if obj.data.materials:
            obj.data.materials[0] = material
        else:
            obj.data.materials.append(material)
    
    def apply_modifier(self, obj, modifier_data):
        """Apply modifier to object"""
        modifier_type = modifier_data.get('type')
        if modifier_type:
            bpy.context.view_layer.objects.active = obj
            bpy.ops.object.modifier_add(type=modifier_type.upper())
            
            # Apply modifier-specific settings
            modifier = obj.modifiers[-1]
            for key, value in modifier_data.get('settings', {}).items():
                if hasattr(modifier, key):
                    setattr(modifier, key, value)

    def get_scene_info(self, params):
        """Get information about the current Blender scene"""
        try:
            scene = bpy.context.scene
            objects = bpy.context.scene.objects
            
            scene_info = {
                "scene_name": scene.name,
                "total_objects": len(objects),
                "object_names": [obj.name for obj in objects],
                "active_object": bpy.context.active_object.name if bpy.context.active_object else None,
                "frame_current": scene.frame_current,
                "frame_start": scene.frame_start,
                "frame_end": scene.frame_end,
                "executed": True
            }
            
            return {
                "message": "Scene info retrieved successfully",
                "scene_info": scene_info,
                "executed": True
            }
            
        except Exception as e:
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def stop_server(self):
        self.running = False
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        print("Blender MCP Server stopped")

# Global server instance
blender_server = None

def start_blender_server():
    global blender_server
    if not blender_server or not blender_server.running:
        blender_server = BlenderMCPServer()
        server_thread = threading.Thread(target=blender_server.start_server)
        server_thread.daemon = True
        server_thread.start()
        print("Blender MCP Server thread started")

def stop_blender_server():
    global blender_server
    if blender_server:
        blender_server.stop_server()

# Blender addon registration
class MESH_OT_start_mcp_server(bpy.types.Operator):
    bl_idname = "mesh.start_mcp_server"
    bl_label = "Start Enhanced MCP Server"
    bl_description = "Start the Enhanced Blender MCP Server for external connections"
    
    def execute(self, context):
        start_blender_server()
        self.report({'INFO'}, "Enhanced MCP Server started on port 9876")
        return {'FINISHED'}

class MESH_OT_stop_mcp_server(bpy.types.Operator):
    bl_idname = "mesh.stop_mcp_server"
    bl_label = "Stop MCP Server"
    bl_description = "Stop the Blender MCP Server"
    
    def execute(self, context):
        stop_blender_server()
        self.report({'INFO'}, "MCP Server stopped")
        return {'FINISHED'}

class VIEW3D_PT_mcp_panel(bpy.types.Panel):
    bl_label = "Enhanced MCP Server"
    bl_idname = "VIEW3D_PT_mcp_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "MCP"
    
    def draw(self, context):
        layout = self.layout
        layout.operator("mesh.start_mcp_server")
        layout.operator("mesh.stop_mcp_server")
        
        layout.separator()
        layout.label(text="Enhanced Commands:")
        layout.label(text="• smart_create - AI object creation")
        layout.label(text="• create_tree - Various tree types")
        layout.label(text="• create_building - Structures")
        layout.label(text="• create_vehicle - Cars, trucks")
        layout.label(text="• create_furniture - Chairs, tables")
        layout.label(text="• create_landscape - Terrain")

def register():
    bpy.utils.register_class(MESH_OT_start_mcp_server)
    bpy.utils.register_class(MESH_OT_stop_mcp_server)
    bpy.utils.register_class(VIEW3D_PT_mcp_panel)
    
    # Auto-start server when addon is enabled
    start_blender_server()

def unregister():
    stop_blender_server()
    bpy.utils.unregister_class(VIEW3D_PT_mcp_panel)
    bpy.utils.unregister_class(MESH_OT_stop_mcp_server)
    bpy.utils.unregister_class(MESH_OT_start_mcp_server)

if __name__ == "__main__":
    register()
