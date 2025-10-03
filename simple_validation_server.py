"""
Simple Validation Server for existing Blender setup
Provides basic asset validation before sending to Blender
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import json
import os
import tempfile
import uuid
from pathlib import Path
import traceback

app = Flask(__name__)
CORS(app)

# Configuration
VALIDATION_DIR = Path("/app/validation")
PREVIEW_DIR = Path("/app/previews")

# Ensure directories exist
VALIDATION_DIR.mkdir(parents=True, exist_ok=True)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

def validate_mesh_data(mesh_data):
    """Basic mesh validation"""
    errors = []
    warnings = []
    metrics = {}
    
    try:
        vertices = mesh_data.get("vertices", [])
        faces = mesh_data.get("faces", [])
        
        # Basic metrics
        metrics["vertex_count"] = len(vertices)
        metrics["face_count"] = len(faces)
        
        # Validation checks
        if len(vertices) == 0:
            errors.append("No vertices found")
        
        if len(faces) == 0:
            errors.append("No faces found")
        
        # Check for reasonable mesh size
        if len(vertices) > 100000:
            warnings.append(f"High vertex count ({len(vertices)}). May impact performance.")
        
        if len(faces) > 200000:
            warnings.append(f"High face count ({len(faces)}). May impact performance.")
        
        # Basic vertex format check
        for i, vertex in enumerate(vertices[:10]):
            if not isinstance(vertex, (list, tuple)) or len(vertex) != 3:
                errors.append(f"Invalid vertex format at index {i}")
                break
        
        # Basic face format check
        for i, face in enumerate(faces[:10]):
            if not isinstance(face, (list, tuple)) or len(face) < 3:
                errors.append(f"Invalid face format at index {i}")
                break
            
            # Check face indices
            for vertex_idx in face:
                if not isinstance(vertex_idx, int) or vertex_idx >= len(vertices):
                    errors.append(f"Invalid vertex index {vertex_idx} in face {i}")
                    break
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "metrics": metrics
        }
        
    except Exception as e:
        return {
            "valid": False,
            "errors": [f"Validation error: {str(e)}"],
            "warnings": [],
            "metrics": {}
        }

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "blender-validation-simple",
        "version": "1.0"
    })

@app.route('/validate/asset', methods=['POST'])
def validate_asset():
    """Validate asset data"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        asset_data = data.get("asset_data", {})
        asset_type = asset_data.get("type", "unknown")
        
        if asset_type == "mesh":
            result = validate_mesh_data(asset_data)
        elif asset_type == "scene":
            # Simple scene validation
            objects = asset_data.get("objects", [])
            result = {
                "valid": len(objects) > 0,
                "errors": ["No objects in scene"] if len(objects) == 0 else [],
                "warnings": [f"Scene has {len(objects)} objects"] if len(objects) > 100 else [],
                "metrics": {"object_count": len(objects)}
            }
        else:
            result = {
                "valid": False,
                "errors": [f"Unknown asset type: {asset_type}"],
                "warnings": [],
                "metrics": {}
            }
        
        # Add processing time
        result["processing_time"] = 0.1
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            "valid": False,
            "errors": [f"Validation failed: {str(e)}"],
            "warnings": [],
            "metrics": {},
            "processing_time": 0.0
        }), 500

@app.route('/generate/preview', methods=['POST'])
def generate_preview():
    """Generate a simple preview (placeholder)"""
    try:
        data = request.get_json()
        asset_data = data.get("asset_data", {})
        
        # Create a simple placeholder preview
        preview_id = str(uuid.uuid4())
        preview_path = PREVIEW_DIR / f"{preview_id}.txt"
        
        with open(preview_path, "w") as f:
            f.write(f"Preview for {asset_data.get('name', 'Unknown Asset')}\n")
            f.write(f"Type: {asset_data.get('type', 'unknown')}\n")
            if 'vertices' in asset_data:
                f.write(f"Vertices: {len(asset_data['vertices'])}\n")
            if 'faces' in asset_data:
                f.write(f"Faces: {len(asset_data['faces'])}\n")
        
        return jsonify({
            "success": True,
            "preview_url": f"/preview/{preview_id}.txt",
            "processing_time": 0.1
        })
        
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e),
            "processing_time": 0.0
        }), 500

@app.route('/preview/quick', methods=['POST'])
def generate_quick_preview():
    """Generate quick preview (same as regular for now)"""
    return generate_preview()

@app.route('/preview/<preview_id>', methods=['GET'])
def get_preview(preview_id):
    """Get preview file"""
    preview_path = PREVIEW_DIR / preview_id
    
    if not preview_path.exists():
        return jsonify({"error": "Preview not found"}), 404
    
    return send_file(str(preview_path))

@app.route('/validation/stats', methods=['GET'])
def validation_stats():
    """Get validation statistics"""
    return jsonify({
        "total_validations": 0,
        "successful_validations": 0,
        "success_rate": 0,
        "cache_size": 0,
        "mesh_processing_available": False
    })

if __name__ == '__main__':
    print("🔍 Starting Simple Blender Validation Server...")
    print(f"   Validation directory: {VALIDATION_DIR}")
    print(f"   Preview directory: {PREVIEW_DIR}")
    
    app.run(host='0.0.0.0', port=9877, debug=True)