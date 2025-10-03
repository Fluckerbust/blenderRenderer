import bpy
import socket
import threading
import json
import traceback

bl_info = {
    "name": "Minimal Blender MCP Test",
    "author": "Test",
    "version": (0, 1),
    "blender": (3, 0, 0),
    "location": "View3D > Sidebar > Test",
    "description": "Minimal test addon",
    "category": "Interface",
}

class MinimalMCPServer:
    def __init__(self, port=9876):
        self.port = port
        self.server_socket = None
        self.running = False
        
    def start_server(self):
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind(('localhost', self.port))
            self.server_socket.listen(5)
            self.running = True
            
            print(f"Minimal MCP Server started on port {self.port}")
            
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
                    
                    response = self.execute_command(message)
                    
                    response_json = json.dumps(response)
                    client_socket.send(response_json.encode('utf-8'))
                    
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
        
        if command == 'get_scene_info':
            return self.get_scene_info()
        elif command == 'create_object':
            return self.create_simple_object(params)
        else:
            return {"error": f"Unknown command: {command}", "executed": False}
    
    def get_scene_info(self):
        """Get basic scene information"""
        try:
            scene = bpy.context.scene
            objects = list(scene.objects)
            
            return {
                "objects": len(objects),
                "object_names": [obj.name for obj in objects[:10]],  # First 10
                "scene_name": scene.name,
                "executed": True
            }
        except Exception as e:
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def create_simple_object(self, params):
        """Create a simple cube - minimal implementation"""
        try:
            print("Starting create_simple_object...")
            
            obj_type = params.get('type', 'cube').lower()
            location = params.get('location', [0, 0, 0])
            name = params.get('name', 'TestObject')
            
            print(f"Creating {obj_type} at {location} named {name}")
            
            # Only support cube for now
            if obj_type == 'cube':
                print("Calling bpy.ops.mesh.primitive_cube_add...")
                bpy.ops.mesh.primitive_cube_add(location=location)
                print("Cube add operation completed")
                
                # Get the created object
                obj = bpy.context.active_object
                if obj:
                    obj.name = name
                    print(f"Object renamed to {name}")
                else:
                    print("Warning: No active object after cube creation")
                
                return {
                    "message": f"Created cube at {location}",
                    "object_name": name,
                    "executed": True
                }
            else:
                return {"error": f"Object type {obj_type} not supported in minimal test", "executed": False}
                
        except Exception as e:
            print(f"Exception in create_simple_object: {e}")
            return {"error": str(e), "executed": False, "traceback": traceback.format_exc()}
    
    def stop_server(self):
        self.running = False
        if self.server_socket:
            self.server_socket.close()

# Global server instance
mcp_server = None

class TestMCPPanel(bpy.types.Panel):
    bl_label = "Minimal MCP Test"
    bl_idname = "VIEW3D_PT_test_mcp"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Test MCP"

    def draw(self, context):
        layout = self.layout
        
        global mcp_server
        if mcp_server and mcp_server.running:
            layout.label(text="Server Running", icon='LINKED')
            layout.operator("test_mcp.stop_server", text="Stop Server")
        else:
            layout.label(text="Server Stopped", icon='UNLINKED')
            layout.operator("test_mcp.start_server", text="Start Server")

class TestMCPStartServer(bpy.types.Operator):
    bl_idname = "test_mcp.start_server"
    bl_label = "Start MCP Server"
    
    def execute(self, context):
        global mcp_server
        if not mcp_server or not mcp_server.running:
            mcp_server = MinimalMCPServer()
            thread = threading.Thread(target=mcp_server.start_server)
            thread.daemon = True
            thread.start()
            self.report({'INFO'}, "Minimal MCP Server started on port 9876")
        return {'FINISHED'}

class TestMCPStopServer(bpy.types.Operator):
    bl_idname = "test_mcp.stop_server"
    bl_label = "Stop MCP Server"
    
    def execute(self, context):
        global mcp_server
        if mcp_server:
            mcp_server.stop_server()
            self.report({'INFO'}, "Minimal MCP Server stopped")
        return {'FINISHED'}

def register():
    bpy.utils.register_class(TestMCPPanel)
    bpy.utils.register_class(TestMCPStartServer)
    bpy.utils.register_class(TestMCPStopServer)

def unregister():
    bpy.utils.unregister_class(TestMCPPanel)
    bpy.utils.unregister_class(TestMCPStartServer)
    bpy.utils.unregister_class(TestMCPStopServer)

if __name__ == "__main__":
    register()
