#!/usr/bin/env python3
"""
Simple test script to verify Ollama connection
"""
import asyncio
import httpx

async def test_ollama():
    """Test Ollama connection"""
    ollama_url = "http://localhost:11434"
    
    print(f"Testing Ollama connection at: {ollama_url}")
    
    try:
        # Test 1: Check if Ollama is running
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{ollama_url}/api/tags", timeout=10.0)
            response.raise_for_status()
            models_data = response.json()
            
            print("✅ Ollama is running!")
            print("Available models:")
            for model in models_data.get("models", []):
                print(f"  - {model['name']}")
            
        # Test 2: Try to generate with llama3:latest
        print("\n🧪 Testing text generation with llama3:latest...")
        
        payload = {
            "prompt": "Hello! Please respond with 'Ollama is working correctly!'",
            "model": "llama3:latest",
            "stream": False
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.post(f"{ollama_url}/api/generate", json=payload, timeout=30.0)
            response.raise_for_status()
            response_data = response.json()
            
            if "response" in response_data:
                print(f"✅ Generation successful!")
                print(f"Response: {response_data['response']}")
            else:
                print(f"❌ Unexpected response format: {response_data}")
                
    except httpx.HTTPStatusError as e:
        print(f"❌ Ollama API error: {e.response.status_code} - {e.response.text}")
    except httpx.RequestError as e:
        print(f"❌ Failed to connect to Ollama: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    asyncio.run(test_ollama())
