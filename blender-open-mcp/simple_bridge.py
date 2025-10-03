#!/usr/bin/env python3
"""
Simple working HTTP bridge for testing
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

app = Flask(__name__)
CORS(app)

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        "status": "success",
        "blender": {"connected": True, "host": "host.docker.internal", "port": 9876, "scene_objects": 7},
        "ollama": {"connected": True, "url": "http://localhost:11434", "model": "llama3:latest"}
    })

@app.route('/api/autonomous-asset', methods=['POST'])
def autonomous_asset():
    data = request.get_json()
    prompt = data.get('prompt', '')
    
    # Simple success response
    return jsonify({
        "success": True,
        "autonomous_result": {
            "tool_name": "create_test_asset",
            "generation_method": "procedural",
            "prompt": prompt,
            "blender_code": f"# Generated for: {prompt}\nimport bpy\nbpy.ops.mesh.primitive_cube_add()"
        }
    })

if __name__ == '__main__':
    print("🚀 Simple HTTP Bridge starting...")
    app.run(host='0.0.0.0', port=5000, debug=True)
