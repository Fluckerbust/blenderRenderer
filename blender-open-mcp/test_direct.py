#!/usr/bin/env python3
"""
Simple test to demonstrate direct Blender control via Ollama
"""
import asyncio
import sys
import os
import json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from blender_open_mcp.server import BlenderConnection
import httpx

async def test_blender_ollama_integration():
    """Test direct Blender control via Ollama"""
    print("🚀 Testing Direct Blender Control via Ollama")
    print("=" * 50)
    
    # Connect to Blender
    print("1. Connecting to Blender...")
    blender = BlenderConnection(host="localhost", port=9876)
    if not blender.connect():
        print("❌ Failed to connect to Blender addon on port 9876")
        return False
    
    print("✅ Connected to Blender!")
    
    # Get current scene info
    scene_info = blender.send_command("get_scene_info")
    print(f"📋 Current scene: {scene_info}")
    
    # Test Ollama with a Blender command
    print("\n2. Asking Ollama to generate Blender commands...")
    
    prompt = f"""
You are controlling Blender 3D software. The current scene has these objects:
{json.dumps(scene_info, indent=2)}

Create a JSON command to add a sphere at position (2, 0, 1). 
Respond with ONLY this JSON format:
{{"command": "create_object", "params": {{"type": "SPHERE", "name": "MySphere", "location": [2, 0, 1]}}}}
"""
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post("http://localhost:11434/api/generate", 
                json={
                    "model": "llama3:latest",
                    "prompt": prompt,
                    "stream": False
                }, timeout=30)
            
            ai_response = response.json()["response"]
            print(f"🤖 AI Response: {ai_response}")
            
            # Try to extract JSON from the response
            try:
                # Look for JSON in the response
                start = ai_response.find('{')
                end = ai_response.rfind('}') + 1
                if start != -1 and end != 0:
                    json_str = ai_response[start:end]
                    command_data = json.loads(json_str)
                    
                    print(f"\n3. Executing Blender command: {command_data}")
                    
                    # Execute the command in Blender
                    result = blender.send_command(
                        command_data["command"], 
                        command_data["params"]
                    )
                    print(f"✅ Blender result: {result}")
                    
                    # Get updated scene info
                    updated_scene = blender.send_command("get_scene_info")
                    print(f"📋 Updated scene: {updated_scene}")
                    
                else:
                    print("❌ Could not extract JSON command from AI response")
                    
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse AI response as JSON: {e}")
                
    except Exception as e:
        print(f"❌ Ollama request failed: {e}")
        return False
    
    # Cleanup
    blender.disconnect()
    print("\n🎉 Test completed successfully!")
    return True

if __name__ == "__main__":
    asyncio.run(test_blender_ollama_integration())
