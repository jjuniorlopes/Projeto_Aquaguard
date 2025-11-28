# src/cache_ui.py

"""
Cache Management UI Components for Streamlit

This module provides UI components for managing the embedding cache
in the Streamlit application.
"""

import streamlit as st
from src.embedding_cache import get_embedding_cache


def display_cache_statistics():
    """
    Display cache statistics in the Streamlit sidebar.
    """
    cache = get_embedding_cache()
    stats = cache.get_cache_stats()

    with st.sidebar.expander("📊 Cache Statistics", expanded=False):
        st.metric("Cache Hits", stats["total_cache_hits"])
        st.metric("Cache Misses", stats["total_cache_misses"])
        st.metric("Hit Rate", stats["cache_hit_rate"])
        st.metric("API Calls Saved", stats["total_api_calls_saved"])
        st.metric("Cached Document Sets", stats["cached_document_sets"])

        cache_size = cache.get_cache_size()
        st.info(f"💾 Cache Size: {cache_size}")


def add_cache_management_controls():
    """
    Add cache management controls to the Streamlit sidebar.
    """
    cache = get_embedding_cache()

    with st.sidebar.expander("🛠️ Cache Management", expanded=False):
        st.write("Manage your embedding cache to save API quota and improve performance.")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔄 Refresh Stats", use_container_width=True):
                st.rerun()

        with col2:
            if st.button("🗑️ Clear Cache", use_container_width=True, type="secondary"):
                if st.session_state.get("confirm_clear_cache", False):
                    cache.clear_cache()
                    st.session_state["confirm_clear_cache"] = False
                    st.rerun()
                else:
                    st.session_state["confirm_clear_cache"] = True
                    st.warning("⚠️ Click again to confirm cache deletion")

        # Reset confirmation after a few seconds
        if st.session_state.get("confirm_clear_cache", False):
            st.caption("⏱️ Confirmation expires in 5 seconds")

        st.divider()

        # Cache information
        st.caption(
            "ℹ️ **About Cache:**\n"
            "- Cache stores FAISS indices to avoid re-computing embeddings\n"
            "- Cache is invalidated if documents change\n"
            "- Clearing cache will require re-embedding on next run"
        )


def show_cache_benefits():
    """
    Display information about cache benefits.
    """
    with st.sidebar.expander("💡 Cache Benefits", expanded=False):
        st.markdown(
            """
            ### Why Caching Matters:

            1. **🚀 Faster Loading**
               - Instant retrieval vs. minutes of processing

            2. **💰 Cost Savings**
               - Avoids repeated API calls
               - Reduces quota usage

            3. **⚡ Better Performance**
               - No network latency
               - No API rate limits

            4. **🔒 Reliability**
               - Works even if API is down
               - No quota exhaustion errors

            ### How It Works:

            - First run: Creates embeddings & saves to disk
            - Subsequent runs: Loads from disk (no API calls!)
            - Cache invalidates if documents change
            """
        )


def display_full_cache_dashboard():
    """
    Display a complete cache management dashboard.
    Combines statistics, controls, and benefits information.
    """
    display_cache_statistics()
    add_cache_management_controls()
    show_cache_benefits()
