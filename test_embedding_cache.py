#!/usr/bin/env python3
"""
Test script for the embedding cache system.

This script tests the basic functionality of the embedding cache
without requiring the full Streamlit application.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.embedding_cache import get_embedding_cache


def test_cache_initialization():
    """Test cache initialization."""
    print("🧪 Test 1: Cache Initialization")
    print("-" * 50)

    cache = get_embedding_cache()
    print(f"✓ Cache initialized")
    print(f"  Cache directory: {cache.cache_dir}")
    print(f"  Embeddings directory: {cache.embeddings_dir}")
    print(f"  FAISS directory: {cache.faiss_dir}")
    print()


def test_cache_metadata():
    """Test cache metadata."""
    print("🧪 Test 2: Cache Metadata")
    print("-" * 50)

    cache = get_embedding_cache()
    metadata = cache.metadata
    print(f"✓ Metadata loaded")
    print(f"  Created at: {metadata.get('created_at', 'N/A')}")
    print(f"  Total cache hits: {metadata.get('total_cache_hits', 0)}")
    print(f"  Total cache misses: {metadata.get('total_cache_misses', 0)}")
    print()


def test_cache_statistics():
    """Test cache statistics."""
    print("🧪 Test 3: Cache Statistics")
    print("-" * 50)

    cache = get_embedding_cache()
    stats = cache.get_cache_stats()
    print(f"✓ Statistics retrieved")
    for key, value in stats.items():
        print(f"  {key}: {value}")
    print()


def test_document_hash():
    """Test document hash calculation."""
    print("🧪 Test 4: Document Hash Calculation")
    print("-" * 50)

    cache = get_embedding_cache()

    # Test with example document paths
    doc_paths = [
        Path("data/NR-15-ANEXO-11.pdf"),
        Path("data/RES-35705.pdf"),
        Path("data/Documentação_GAS.pdf")
    ]

    # Check which documents exist
    existing_docs = [p for p in doc_paths if p.exists()]

    if existing_docs:
        doc_hash = cache._compute_documents_hash(existing_docs)
        print(f"✓ Document hash computed")
        print(f"  Documents: {[p.name for p in existing_docs]}")
        print(f"  Hash: {doc_hash[:16]}...")
        print()

        # Check if index exists
        exists, computed_hash = cache.faiss_index_exists(existing_docs)
        print(f"✓ Cache existence check")
        print(f"  Cache exists: {exists}")
        print(f"  Document hash: {computed_hash[:16]}...")
        print()
    else:
        print(f"⚠️  No PDF documents found in data/ directory")
        print(f"  Expected documents:")
        for p in doc_paths:
            print(f"    - {p}")
        print()


def test_cache_size():
    """Test cache size calculation."""
    print("🧪 Test 5: Cache Size")
    print("-" * 50)

    cache = get_embedding_cache()
    size = cache.get_cache_size()
    print(f"✓ Cache size calculated")
    print(f"  Total size: {size}")
    print()


def test_faiss_index_path():
    """Test FAISS index path generation."""
    print("🧪 Test 6: FAISS Index Path")
    print("-" * 50)

    cache = get_embedding_cache()

    test_hash = "abc123def456"
    index_path = cache.get_faiss_index_path(test_hash)

    print(f"✓ FAISS index path generated")
    print(f"  Hash: {test_hash}")
    print(f"  Path: {index_path}")
    print(f"  Expected files:")
    print(f"    - {index_path / 'index.faiss'}")
    print(f"    - {index_path / 'index.pkl'}")
    print()


def run_all_tests():
    """Run all tests."""
    print("=" * 50)
    print("🚀 Embedding Cache Test Suite")
    print("=" * 50)
    print()

    try:
        test_cache_initialization()
        test_cache_metadata()
        test_cache_statistics()
        test_document_hash()
        test_cache_size()
        test_faiss_index_path()

        print("=" * 50)
        print("✅ All tests completed successfully!")
        print("=" * 50)
        print()

        # Display summary
        cache = get_embedding_cache()
        stats = cache.get_cache_stats()
        print("📊 Cache Summary:")
        print(f"  • Cache directory: {cache.cache_dir}")
        print(f"  • Cache size: {cache.get_cache_size()}")
        print(f"  • Cache hits: {stats['total_cache_hits']}")
        print(f"  • Cache misses: {stats['total_cache_misses']}")
        print(f"  • Hit rate: {stats['cache_hit_rate']}")
        print(f"  • Cached document sets: {stats['cached_document_sets']}")
        print()

        if stats['cached_document_sets'] > 0:
            print("✅ Cache is working! You have cached document sets.")
        else:
            print("ℹ️  No cached document sets yet. Run the Streamlit app to build cache.")
        print()

    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    run_all_tests()
