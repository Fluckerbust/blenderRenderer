#!/usr/bin/env python3
"""
Test script to verify Blender MCP server connectivity
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from blender_open_mcp.server import get_blender_connection, query_ollama

async def test_connections():
    """Test all connections"""
    print("🔍 Testing Blender MCP Server Connections...")
    print("=" * 50)
    
    # Test 1: Blender Connection
    print("\n1. Testing Blender Connection...")
    try:
        blender = get_blender_connection()
        result = blender.send_command("get_scene_info")
        print("✅ Blender connection successful!")
        print(f"Scene info: {result}")
    except Exception as e:
        print(f"❌ Blender connection failed: {e}")
        return False
    
    # Test 2: Ollama Connection
    print("\n2. Testing Ollama Connection...")
    try:
        response = await query_ollama("Hello! Respond with 'Ollama is working'")
        print("✅ Ollama connection successful!")
        print(f"Response: {response}")
    except Exception as e:
        print(f"❌ Ollama connection failed: {e}")
        return False
    
    # Test 3: Combined Test - AI Command to Blender
    print("\n3. Testing AI -> Blender Integration...")
    try:
        ai_prompt = "What objects are currently in the Blender scene?"
        response = await query_ollama(f"Based on this Blender scene info: {result}, {ai_prompt}")
        print("✅ AI-Blender integration working!")
        print(f"AI Response: {response}")
    except Exception as e:
        print(f"❌ AI-Blender integration failed: {e}")
        return False
    
    print("\n🎉 All tests passed! Your Blender MCP server is fully functional!")
    return True

if __name__ == "__main__":
    asyncio.run(test_connections())
