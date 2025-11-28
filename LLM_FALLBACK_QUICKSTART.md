# 🚀 LLM Fallback - Quick Start

## ⚡ Início Rápido (3 Passos)

### 1. Atualizar Dependências

```bash
poetry install
```

Isso instalará:
- ✅ `langchain-huggingface` - Suporte a embeddings locais
- ✅ `sentence-transformers` - Modelos de embeddings
- ✅ `requests` - Para verificar Ollama

### 2. Configurar (Opcional)

Se quiser usar Ollama local, instale:

```bash
# Mac
brew install ollama

# Iniciar servidor (deixar rodando)
ollama serve

# Em outro terminal, baixar modelo
ollama pull llama3.2:3b
```

### 3. Rodar

```bash
poetry run streamlit run app.py
```

**Pronto! 🎉** O app agora tem fallback automático.

---

## 🔍 Como Saber Se Está Funcionando?

### Na Sidebar

**Com Gemini:**
```
✅ Usando Google Gemini
✅ Embeddings: Google Gemini
```

**Com Ollama (fallback):**
```
🦙 Usando Llama local (Ollama)
🤗 Embeddings: HuggingFace local
```

### Status dos LLMs

Clique em "🤖 Status dos LLMs" na sidebar:

```
Provedor Preferido: auto

Google Gemini:
✅ Disponível (API key configurada)

Ollama (Local):
❌ Indisponível (servidor não rodando)
```

---

## 🎯 Cenários de Uso

### Cenário 1: Só Gemini (Padrão)

**Configuração:**
```toml
# .streamlit/secrets.toml
GOOGLE_API_KEY = "sua-chave"
```

**Resultado:**
- Usa Gemini normalmente
- Se quota esgotar → Erro (pede para instalar Ollama)

### Cenário 2: Gemini + Ollama (Recomendado)

**Configuração:**
```bash
# 1. Instalar Ollama
brew install ollama

# 2. Iniciar servidor
ollama serve &

# 3. Baixar modelo
ollama pull llama3.2:3b

# 4. Configurar secrets
# GOOGLE_API_KEY = "sua-chave"
# LLM_PROVIDER = "auto"
```

**Resultado:**
- Usa Gemini normalmente
- Se quota esgotar → Fallback automático para Ollama 🦙
- Sem interrupção!

### Cenário 3: Só Ollama (Desenvolvimento)

**Configuração:**
```toml
# .streamlit/secrets.toml
LLM_PROVIDER = "ollama"
OLLAMA_MODEL = "llama3.2:3b"
```

**Resultado:**
- Usa apenas Ollama
- Não gasta quota do Gemini
- Testes ilimitados

---

## 🐛 Troubleshooting Rápido

### Erro: "No module named 'sentence_transformers'"

```bash
poetry install
```

### Erro: "Nenhum LLM disponível"

**Opção A:** Adicionar API key do Gemini
```toml
GOOGLE_API_KEY = "sua-chave"
```

**Opção B:** Instalar Ollama
```bash
brew install ollama
ollama serve &
ollama pull llama3.2:3b
```

### Ollama não inicia

```bash
# Verificar se está instalado
ollama --version

# Iniciar servidor
ollama serve

# Verificar se está rodando
curl http://localhost:11434/api/tags
```

### Embeddings lentos na primeira vez

- Normal! HuggingFace baixa modelo (~100MB)
- Próximas vezes são rápidas
- Modelo fica cached localmente

---

## 📚 Documentação Completa

- **[LLM_FALLBACK_GUIDE.md](LLM_FALLBACK_GUIDE.md)** - Guia completo (500+ linhas)
- **[.streamlit/secrets.toml.example](.streamlit/secrets.toml.example)** - Template de configuração

---

## 🎊 Resumo

### O Que Você Ganhou

✅ **Resiliência** - Funciona mesmo sem Gemini
✅ **Economia** - Não gasta quota em testes
✅ **Privacidade** - Opção 100% local
✅ **Zero Config** - Fallback automático
✅ **Embeddings Locais** - HuggingFace gratuito

### Comando Único

```bash
poetry install && poetry run streamlit run app.py
```

**Agora você tem LLM com fallback automático! 🚀🦙**

---

## ⚙️ Configurações Avançadas

### Escolher Modelo Ollama

```toml
# Rápido (1GB)
OLLAMA_MODEL = "llama3.2:1b"

# Balanceado (3GB) - Padrão
OLLAMA_MODEL = "llama3.2:3b"

# Melhor qualidade (8GB)
OLLAMA_MODEL = "llama3.1:8b"
```

### Escolher Embeddings Local

```toml
# Rápido (80MB) - Padrão
EMBEDDINGS_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Melhor qualidade (420MB)
EMBEDDINGS_MODEL = "sentence-transformers/all-mpnet-base-v2"
```

### Forçar Provedor

```toml
# Automático - Recomendado
LLM_PROVIDER = "auto"

# Somente Gemini
LLM_PROVIDER = "gemini"

# Somente Ollama
LLM_PROVIDER = "ollama"
```

---

**Dúvidas? Consulte [LLM_FALLBACK_GUIDE.md](LLM_FALLBACK_GUIDE.md)** 📖
