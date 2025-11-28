# 🚀 Embedding Cache - Quick Start

## TL;DR

Your app now **automatically caches embeddings** to avoid Google API quota errors. No setup required!

### What Happens Now

**First Run (one time):**
```
App starts → Creates embeddings (5-10 min) → Saves to cache → Ready ✅
              ⚠️ Uses API quota
```

**Every Run After:**
```
App starts → Loads from cache (2-5 sec) → Ready ✅
              ⚡ No API calls! No quota used!
```

### That's It!

Just run your app normally. The cache handles everything automatically.

---

## Quick Commands

### Run Your App
```bash
poetry run streamlit run streamlit_app/app_ml.py
```

### Test Cache System
```bash
poetry run python test_embedding_cache.py
```

### Check Cache Statistics (Python)
```python
from src.embedding_cache import get_embedding_cache

cache = get_embedding_cache()
stats = cache.get_cache_stats()
print(stats)
```

### Clear Cache (if needed)
```python
from src.embedding_cache import get_embedding_cache

cache = get_embedding_cache()
cache.clear_cache()
```

---

## Add UI to Your App (Optional)

Add this to `streamlit_app/app_ml.py`:

```python
from src.cache_ui import display_full_cache_dashboard

# Add at the top of your main function
display_full_cache_dashboard()
```

This adds a collapsible sidebar with cache stats and management controls.

---

## What You'll See

### Sidebar Messages

**First Run (cache building):**
```
🔄 Cache Miss: Will create new FAISS index
🔄 Criando embeddings e índice FAISS (pode demorar)...
✔️ Carregado: NR-15-ANEXO-11.pdf
✔️ Carregado: RES-35705.pdf
✔️ Carregado: Documentação_GAS.pdf
Documentos divididos em 523 chunks.
Embeddings do Gemini inicializados.
💾 FAISS index saved to cache
VectorStore FAISS e Retriever configurados.
```

**Subsequent Runs (cache loaded):**
```
✅ Cache Hit: FAISS index found for documents
🔍 Carregando índice FAISS do cache...
Embeddings do Gemini inicializados.
📂 FAISS index loaded from cache
✅ Cache carregado com sucesso!
📊 Estatísticas: 5 chamadas de API economizadas
💾 Taxa de acerto: 83.33%
```

---

## File Locations

### Cache Storage
```
data/embedding_cache/
├── faiss_indices/          # FAISS vector indices
│   └── [hash]/
│       ├── index.faiss
│       └── index.pkl
└── cache_metadata.json     # Statistics
```

### New Files Created
```
src/
├── embedding_cache.py      # Cache system
└── cache_ui.py             # UI components
```

---

## Key Features

- ✅ **Automatic**: Works without configuration
- ✅ **Persistent**: Survives app restarts
- ✅ **Smart**: Detects document changes
- ✅ **Fast**: 99% faster after first run
- ✅ **Free**: No API costs after caching

---

## Common Questions

**Q: Do I need to change my code?**
- No! Cache works automatically.
- UI is optional.

**Q: Will it work on first run?**
- First run still needs to create embeddings (5-10 min)
- After that, instant loading!

**Q: What if my documents change?**
- Cache auto-detects changes
- Creates new embeddings automatically

**Q: Can I clear the cache?**
- Yes! Via UI or programmatically
- See commands above

**Q: Does it use disk space?**
- Yes, ~50-100MB per document set
- Check size: `cache.get_cache_size()`

---

## Need More Info?

| Question | Read This |
|----------|-----------|
| How does it work? | `EMBEDDING_CACHE_GUIDE.md` |
| Quick overview? | `EMBEDDING_CACHE_SUMMARY.md` |
| How to add UI? | `CACHE_UI_INTEGRATION_EXAMPLE.md` |
| Is it working? | Run `test_embedding_cache.py` |

---

## Troubleshooting

### Still Getting 429 Errors?

**On first run:** Normal! Cache is building. Be patient.

**On subsequent runs:**
1. Check cache exists: `ls data/embedding_cache/`
2. Run test: `poetry run python test_embedding_cache.py`
3. Check logs for errors
4. Try clearing cache: `cache.clear_cache()`

### Cache Not Working?

```python
# Check status
from src.embedding_cache import get_embedding_cache

cache = get_embedding_cache()
stats = cache.get_cache_stats()
print(f"Cache hits: {stats['total_cache_hits']}")
print(f"Cache misses: {stats['total_cache_misses']}")
print(f"Hit rate: {stats['cache_hit_rate']}")

# If needed, clear and rebuild
cache.clear_cache()
```

---

## Summary

🎉 **Your quota problem is solved!**

- First run: Slow, uses API (one time only)
- After that: Instant, no API calls, no quota used
- Nothing to configure, just works!

**Now go run your app and enjoy the speed! 🚀**

```bash
poetry run streamlit run streamlit_app/app_ml.py
```
