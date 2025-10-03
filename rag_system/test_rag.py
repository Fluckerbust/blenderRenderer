#!/usr/bin/env python3
"""
Simple initialization and test script for the RAG system
Use this to quickly test if everything is working
"""

import os
import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rag_system import create_rag_system, create_default_config

def test_rag_system():
    """Quick test of the RAG system components"""
    
    print("=" * 60)
    print("BLENDER DOCUMENTATION RAG SYSTEM TEST")
    print("=" * 60)
    
    # Configuration
    api_docs_path = "blender_python_reference_4_5"  # Adjust path as needed
    manual_docs_path = "blender_manual_v450_en.html"  # Adjust path as needed
    db_path = "test_database"
    
    print(f"API docs path: {api_docs_path}")
    print(f"Manual docs path: {manual_docs_path}")
    print(f"Database path: {db_path}")
    
    # Check if paths exist
    api_exists = Path(api_docs_path).exists()
    manual_exists = Path(manual_docs_path).exists()
    
    print(f"API docs exist: {api_exists}")
    print(f"Manual docs exist: {manual_exists}")
    
    if not api_exists and not manual_exists:
        print("\nWARNING: No documentation folders found!")
        print("Please ensure you have the Blender documentation folders available.")
        print("You can download them from:")
        print("- API docs: https://docs.blender.org/api/current/")
        print("- Manual: https://docs.blender.org/manual/en/latest/")
        return False
    
    # Create configuration
    config = create_default_config(api_docs_path, manual_docs_path, db_path)
    
    print(f"\nConfiguration:")
    print(f"- Chunk size: {config.chunk_size}")
    print(f"- Embedding model: {config.embedding_model}")
    print(f"- Default top_k: {config.default_top_k}")
    
    # Test system creation
    print(f"\nCreating RAG system...")
    try:
        rag_system = create_rag_system(config)
        print("✓ RAG system created successfully")
    except Exception as e:
        print(f"✗ Failed to create RAG system: {e}")
        return False
    
    # Test initialization
    print(f"Initializing RAG system...")
    try:
        if rag_system.initialize():
            print("✓ RAG system initialized successfully")
        else:
            print("✗ RAG system initialization failed")
            return False
    except Exception as e:
        print(f"✗ RAG system initialization error: {e}")
        return False
    
    # Test health check
    print(f"Performing health check...")
    try:
        health = rag_system.health_check()
        print(f"✓ Health status: {health['overall_status']}")
        
        if health['issues']:
            print(f"  Issues: {', '.join(health['issues'])}")
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return False
    
    # Test statistics
    print(f"Getting system statistics...")
    try:
        stats = rag_system.get_system_stats()
        db_stats = stats.get('database_stats', {})
        print(f"✓ Total chunks: {db_stats.get('total_chunks', 0)}")
        print(f"✓ Index dimension: {db_stats.get('index_dimension', 0)}")
    except Exception as e:
        print(f"✗ Failed to get statistics: {e}")
        return False
    
    # Test a simple query
    if db_stats.get('total_chunks', 0) > 0:
        print(f"\nTesting query...")
        try:
            response = rag_system.query("How to create a cube in Blender?", top_k=3)
            print(f"✓ Query successful")
            print(f"  Results: {response.total_results}")
            print(f"  Search time: {response.search_time:.3f}s")
            print(f"  Confidence: {response.confidence_score:.3f}")
            
            if response.retrieved:
                print(f"  First result: {response.retrieved[0]['section']}")
        except Exception as e:
            print(f"✗ Query failed: {e}")
            return False
    else:
        print(f"\nSkipping query test (no chunks indexed)")
    
    # Cleanup
    print(f"\nShutting down...")
    rag_system.shutdown()
    print("✓ Shutdown complete")
    
    print(f"\n" + "=" * 60)
    print("RAG SYSTEM TEST COMPLETED SUCCESSFULLY!")
    print("=" * 60)
    
    return True

def main():
    """Main function"""
    
    print("Blender Documentation RAG System - Quick Test")
    print("This script will test basic RAG system functionality\n")
    
    success = test_rag_system()
    
    if success:
        print("\nThe RAG system is working correctly!")
        print("You can now:")
        print("1. Run the API server: python api_server.py")
        print("2. Use Docker: docker-compose up")
        print("3. Integrate with your autonomous agents")
    else:
        print("\nThere were issues with the RAG system.")
        print("Please check the error messages above and fix any problems.")
        sys.exit(1)

if __name__ == "__main__":
    main()
