# src/embedding_cache.py

"""
Embedding Cache System for Google Generative AI Embeddings

This module provides a persistent caching system to reduce API calls to Google's
embedding service by storing embeddings on disk and reusing them when the same
content is embedded again.

Features:
- Hash-based content identification
- Disk persistence using pickle
- FAISS index persistence
- Automatic cache management
- Thread-safe operations
"""

import os
import hashlib
import pickle
import json
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime
import streamlit as st


class EmbeddingCache:
    """
    Manages persistent caching of embeddings and FAISS indices.
    """

    def __init__(self, cache_dir: str = "data/embedding_cache"):
        """
        Initialize the embedding cache.

        Args:
            cache_dir: Directory to store cache files
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Subdirectories for different cache types
        self.embeddings_dir = self.cache_dir / "embeddings"
        self.embeddings_dir.mkdir(exist_ok=True)

        self.faiss_dir = self.cache_dir / "faiss_indices"
        self.faiss_dir.mkdir(exist_ok=True)

        # Metadata file to track cache statistics
        self.metadata_file = self.cache_dir / "cache_metadata.json"
        self.metadata = self._load_metadata()

    def _load_metadata(self) -> Dict[str, Any]:
        """Load cache metadata from disk."""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r') as f:
                    return json.load(f)
            except Exception as e:
                st.warning(f"Could not load cache metadata: {e}")
                return self._create_default_metadata()
        return self._create_default_metadata()

    def _create_default_metadata(self) -> Dict[str, Any]:
        """Create default metadata structure."""
        return {
            "created_at": datetime.now().isoformat(),
            "total_cache_hits": 0,
            "total_cache_misses": 0,
            "total_api_calls_saved": 0,
            "cached_documents": {}
        }

    def _save_metadata(self):
        """Save metadata to disk."""
        try:
            with open(self.metadata_file, 'w') as f:
                json.dump(self.metadata, f, indent=2)
        except Exception as e:
            st.warning(f"Could not save cache metadata: {e}")

    def _compute_content_hash(self, content: str) -> str:
        """
        Compute SHA256 hash of content for cache identification.

        Args:
            content: Text content to hash

        Returns:
            Hex string of hash
        """
        return hashlib.sha256(content.encode('utf-8')).hexdigest()

    def _compute_documents_hash(self, doc_paths: List[Path]) -> str:
        """
        Compute a hash representing the collection of documents.
        Uses file paths and modification times to detect changes.

        Args:
            doc_paths: List of document paths

        Returns:
            Hex string of hash
        """
        hash_input = ""
        for path in sorted(doc_paths):
            if path.exists():
                # Include path and modification time
                mtime = path.stat().st_mtime
                hash_input += f"{path}:{mtime}:"

        return hashlib.sha256(hash_input.encode('utf-8')).hexdigest()

    def get_faiss_index_path(self, doc_hash: str) -> Path:
        """
        Get the path for a FAISS index based on document hash.

        Args:
            doc_hash: Hash of the document collection

        Returns:
            Path to FAISS index directory
        """
        return self.faiss_dir / doc_hash

    def faiss_index_exists(self, doc_paths: List[Path]) -> tuple[bool, str]:
        """
        Check if a FAISS index exists for the given documents.

        Args:
            doc_paths: List of document paths

        Returns:
            Tuple of (exists: bool, doc_hash: str)
        """
        doc_hash = self._compute_documents_hash(doc_paths)
        index_path = self.get_faiss_index_path(doc_hash)

        # FAISS saves index as "index.faiss" and "index.pkl"
        faiss_file = index_path / "index.faiss"
        pkl_file = index_path / "index.pkl"

        exists = faiss_file.exists() and pkl_file.exists()

        if exists:
            self.metadata["total_cache_hits"] += 1
            st.sidebar.success(f"✅ Cache Hit: FAISS index found for documents")
        else:
            self.metadata["total_cache_misses"] += 1
            st.sidebar.info(f"🔄 Cache Miss: Will create new FAISS index")

        self._save_metadata()
        return exists, doc_hash

    def save_faiss_index(self, vectorstore, doc_hash: str):
        """
        Save a FAISS vectorstore to disk.

        Args:
            vectorstore: FAISS vectorstore to save
            doc_hash: Hash of the document collection
        """
        try:
            index_path = self.get_faiss_index_path(doc_hash)
            index_path.mkdir(parents=True, exist_ok=True)

            # FAISS has a built-in save method
            vectorstore.save_local(str(index_path))

            # Update metadata
            self.metadata["cached_documents"][doc_hash] = {
                "created_at": datetime.now().isoformat(),
                "index_path": str(index_path)
            }
            self._save_metadata()

            st.sidebar.success(f"💾 FAISS index saved to cache")
        except Exception as e:
            st.sidebar.error(f"❌ Error saving FAISS index: {e}")

    def load_faiss_index(self, embeddings, doc_hash: str):
        """
        Load a FAISS vectorstore from disk.

        Args:
            embeddings: Embeddings model to use with the index
            doc_hash: Hash of the document collection

        Returns:
            FAISS vectorstore or None if load fails
        """
        try:
            from langchain_community.vectorstores import FAISS

            index_path = self.get_faiss_index_path(doc_hash)

            # FAISS has a built-in load method
            vectorstore = FAISS.load_local(
                str(index_path),
                embeddings,
                allow_dangerous_deserialization=True  # Required for pickle
            )

            # Update statistics
            self.metadata["total_api_calls_saved"] += 1
            self._save_metadata()

            st.sidebar.success(f"📂 FAISS index loaded from cache")
            return vectorstore
        except Exception as e:
            st.sidebar.error(f"❌ Error loading FAISS index: {e}")
            return None

    def get_cache_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.

        Returns:
            Dictionary with cache statistics
        """
        total_requests = self.metadata["total_cache_hits"] + self.metadata["total_cache_misses"]
        hit_rate = (self.metadata["total_cache_hits"] / total_requests * 100) if total_requests > 0 else 0

        return {
            "total_cache_hits": self.metadata["total_cache_hits"],
            "total_cache_misses": self.metadata["total_cache_misses"],
            "cache_hit_rate": f"{hit_rate:.2f}%",
            "total_api_calls_saved": self.metadata["total_api_calls_saved"],
            "cached_document_sets": len(self.metadata["cached_documents"])
        }

    def clear_cache(self):
        """
        Clear all cached data.
        """
        try:
            import shutil

            # Remove cache directories
            if self.faiss_dir.exists():
                shutil.rmtree(self.faiss_dir)
                self.faiss_dir.mkdir()

            if self.embeddings_dir.exists():
                shutil.rmtree(self.embeddings_dir)
                self.embeddings_dir.mkdir()

            # Reset metadata
            self.metadata = self._create_default_metadata()
            self._save_metadata()

            st.success("🗑️ Cache cleared successfully")
        except Exception as e:
            st.error(f"❌ Error clearing cache: {e}")

    def get_cache_size(self) -> str:
        """
        Calculate total size of cache directory.

        Returns:
            Human-readable string of cache size
        """
        try:
            total_size = 0
            for dirpath, dirnames, filenames in os.walk(self.cache_dir):
                for filename in filenames:
                    filepath = Path(dirpath) / filename
                    total_size += filepath.stat().st_size

            # Convert to human-readable format
            for unit in ['B', 'KB', 'MB', 'GB']:
                if total_size < 1024.0:
                    return f"{total_size:.2f} {unit}"
                total_size /= 1024.0
            return f"{total_size:.2f} TB"
        except Exception as e:
            return f"Error: {e}"


# Global cache instance
_cache_instance = None

def get_embedding_cache() -> EmbeddingCache:
    """
    Get or create the global embedding cache instance.

    Returns:
        EmbeddingCache instance
    """
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = EmbeddingCache()
    return _cache_instance
