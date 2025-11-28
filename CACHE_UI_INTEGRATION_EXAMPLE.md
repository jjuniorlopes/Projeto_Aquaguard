# Cache UI Integration Example

This guide shows you how to add the cache management UI to your Streamlit application.

## Quick Integration

Add these lines to your Streamlit app (e.g., `streamlit_app/app_ml.py`):

### Option 1: Full Dashboard (Recommended)

Add to the beginning of your main function:

```python
from src.cache_ui import display_full_cache_dashboard

def main():
    st.title("AquaGuard ML Dashboard")

    # Add cache dashboard to sidebar
    display_full_cache_dashboard()

    # Your existing code continues here...
```

### Option 2: Custom Components

Pick and choose individual components:

```python
from src.cache_ui import (
    display_cache_statistics,
    add_cache_management_controls,
    show_cache_benefits
)

def main():
    st.title("AquaGuard ML Dashboard")

    # Add only what you want
    display_cache_statistics()      # Shows cache metrics
    add_cache_management_controls() # Adds clear/refresh buttons
    show_cache_benefits()           # Shows info about caching

    # Your existing code continues here...
```

## Complete Example

Here's a complete example showing where to add the cache UI:

```python
import streamlit as st
from pathlib import Path
from src.llm_agent import (
    initialize_sql_agent,
    load_and_process_documents,
    setup_rag_chain,
    run_agent_query
)
from src.cache_ui import display_full_cache_dashboard  # <-- ADD THIS

def main():
    st.set_page_config(
        page_title="AquaGuard ML",
        page_icon="💧",
        layout="wide"
    )

    st.title("💧 AquaGuard ML Dashboard")

    # ADD CACHE DASHBOARD HERE - BEFORE OTHER SIDEBAR ELEMENTS
    display_full_cache_dashboard()  # <-- ADD THIS

    # Your existing sidebar elements
    st.sidebar.header("Configuração")

    # Your existing code for loading documents, etc.
    pdf_paths = [
        Path("data/NR-15-ANEXO-11.pdf"),
        Path("data/RES-35705.pdf"),
        Path("data/Documentação_GAS.pdf")
    ]

    # Load documents (will use cache automatically)
    retriever = load_and_process_documents(pdf_paths, st.secrets["GOOGLE_API_KEY"])

    # Rest of your application...

if __name__ == "__main__":
    main()
```

## What You'll See

After adding the cache UI, your sidebar will show:

### 📊 Cache Statistics (Collapsed by default)
```
Cache Hits: 15
Cache Misses: 3
Hit Rate: 83.33%
API Calls Saved: 15
Cached Document Sets: 2
💾 Cache Size: 45.23 MB
```

### 🛠️ Cache Management (Collapsed by default)
```
[🔄 Refresh Stats] [🗑️ Clear Cache]

ℹ️ About Cache:
- Cache stores FAISS indices to avoid re-computing embeddings
- Cache is invalidated if documents change
- Clearing cache will require re-embedding on next run
```

### 💡 Cache Benefits (Collapsed by default)
```
Why Caching Matters:
1. 🚀 Faster Loading - Instant retrieval vs. minutes of processing
2. 💰 Cost Savings - Avoids repeated API calls
...
```

## Minimal Integration (No UI)

If you don't want any UI, the caching still works automatically! Just use the updated `load_and_process_documents()` function as normal:

```python
from src.llm_agent import load_and_process_documents

# This will use cache automatically, no UI needed
retriever = load_and_process_documents(doc_paths, google_api_key)
```

You'll see cache status in the sidebar:
- "✅ Cache Hit: FAISS index found for documents"
- "🔄 Cache Miss: Will create new FAISS index"

## Programmatic Cache Management

You can also manage cache programmatically:

```python
from src.embedding_cache import get_embedding_cache

# Get cache instance
cache = get_embedding_cache()

# Get statistics
stats = cache.get_cache_stats()
print(f"Hit rate: {stats['cache_hit_rate']}")

# Clear cache
cache.clear_cache()

# Check cache size
size = cache.get_cache_size()
print(f"Cache size: {size}")
```

## Testing the Integration

1. **Run your app** for the first time:
   - You'll see "Cache Miss" messages
   - Embeddings will be created (takes 5-10 minutes)
   - Cache will be saved automatically

2. **Restart your app**:
   - You'll see "Cache Hit" messages
   - Embeddings load instantly (2-5 seconds)
   - No API calls made!

3. **Check statistics**:
   - Open the "📊 Cache Statistics" section
   - See your hit rate and API calls saved

## Tips

1. **Placement**: Add cache UI at the top of your sidebar, before other elements
2. **Collapsed by default**: All sections are collapsed to save space
3. **No code changes needed**: Just add the import and one function call
4. **Optional**: You can skip the UI entirely - caching still works!

## Troubleshooting

**Q: Cache UI not showing?**
- Check that you imported from `src.cache_ui`
- Verify the function is called inside your main function
- Make sure it's called before `st.sidebar` elements

**Q: Cache not working?**
- Check `data/embedding_cache/` directory exists
- Review the cache statistics
- Check sidebar messages for errors

**Q: Want to test cache clearing?**
1. Note your current cache statistics
2. Click "Clear Cache" button (click twice to confirm)
3. Restart app - cache will rebuild

## Summary

**Easiest integration:**
```python
from src.cache_ui import display_full_cache_dashboard

display_full_cache_dashboard()  # Add this one line
```

**That's it!** The cache system is now fully functional with UI. 🎉
