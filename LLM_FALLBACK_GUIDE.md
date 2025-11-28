# 🦙 Guia de LLM com Fallback Automático

## 🎯 Visão Geral

O AquaGuard agora possui um **sistema inteligente de fallback para LLMs**, permitindo que a aplicação funcione mesmo quando:

- ❌ API do Google Gemini não está disponível
- ❌ Quota de API foi excedida
- ❌ Não há conexão com internet
- ❌ Usuário não tem API key

### Como Funciona

```
┌─────────────────────────────────────┐
│  Tentativa 1: Google Gemini         │
│  ✅ API key configurada?            │
│  ✅ Quota disponível?                │
│  ✅ Conexão OK?                      │
└───────────┬─────────────────────────┘
            │
            ├─ SIM → Usa Gemini ✅
            │
            └─ NÃO ↓
┌─────────────────────────────────────┐
│  Tentativa 2: Llama (Ollama Local)  │
│  ✅ Ollama está rodando?            │
│  ✅ Modelo instalado?                │
└───────────┬─────────────────────────┘
            │
            ├─ SIM → Usa Llama 🦙
            │
            └─ NÃO → Erro ❌
```

---

## 🚀 Configuração Rápida

### 1. Opção 1: Google Gemini (Recomendado)

**Vantagens:**
- ✅ Melhor qualidade de resposta
- ✅ Mais rápido
- ✅ Suporta embedding de alta qualidade
- ✅ Multimodal (imagens, vídeos)

**Desvantagens:**
- ❌ Requer API key
- ❌ Tem limites de quota
- ❌ Precisa de internet

**Setup:**

1. Obter API key: https://aistudio.google.com/
2. Adicionar em `.streamlit/secrets.toml`:

```toml
GOOGLE_API_KEY = "sua-chave-aqui"
LLM_PROVIDER = "auto"  # ou "gemini"
```

### 2. Opção 2: Llama Local via Ollama (Backup)

**Vantagens:**
- ✅ Gratuito e ilimitado
- ✅ Funciona offline
- ✅ Privacidade total (dados não saem da máquina)
- ✅ Sem quota limits

**Desvantagens:**
- ❌ Qualidade inferior ao Gemini
- ❌ Mais lento
- ❌ Requer instalação local
- ❌ Usa CPU/RAM

**Setup:**

#### MacOS

```bash
# 1. Instalar Ollama
brew install ollama

# 2. Iniciar servidor
ollama serve

# 3. Baixar modelo (em outro terminal)
ollama pull llama3.2:3b

# Modelo recomendado: llama3.2:3b (3GB)
# Alternativas:
# - llama3.2:1b (muito rápido, 1GB)
# - llama3.1:8b (melhor qualidade, 8GB)
```

#### Linux

```bash
# 1. Instalar Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 2. Iniciar servidor
ollama serve

# 3. Baixar modelo
ollama pull llama3.2:3b
```

#### Windows

1. Baixar de: https://ollama.ai/download
2. Instalar e rodar
3. Abrir terminal e executar:

```bash
ollama pull llama3.2:3b
```

---

## ⚙️ Configuração Avançada

### Escolher Provedor Específico

Em `.streamlit/secrets.toml`:

```toml
# Opções: "auto", "gemini", "ollama"
LLM_PROVIDER = "auto"  # Recomendado (fallback automático)
# LLM_PROVIDER = "gemini"  # Força Gemini apenas
# LLM_PROVIDER = "ollama"  # Força Ollama apenas

# Configurações Gemini
GOOGLE_API_KEY = "sua-chave"

# Configurações Ollama
OLLAMA_MODEL = "llama3.2:3b"  # Modelo padrão

# Embeddings
EMBEDDINGS_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
```

### Modelos Ollama Disponíveis

| Modelo | Tamanho | Velocidade | Qualidade | Uso Recomendado |
|--------|---------|------------|-----------|-----------------|
| `llama3.2:1b` | 1GB | ⚡⚡⚡ | ⭐⭐ | Teste rápido |
| `llama3.2:3b` | 3GB | ⚡⚡ | ⭐⭐⭐ | **Padrão** |
| `llama3.1:8b` | 8GB | ⚡ | ⭐⭐⭐⭐ | Melhor qualidade |
| `mistral:7b` | 7GB | ⚡ | ⭐⭐⭐⭐ | Alternativa |

**Baixar modelo:**
```bash
ollama pull llama3.2:3b
```

**Trocar modelo:**
```toml
# Em .streamlit/secrets.toml
OLLAMA_MODEL = "llama3.1:8b"
```

---

## 📊 Comparação de Performance

### Google Gemini

| Métrica | Valor |
|---------|-------|
| **Velocidade** | ⚡⚡⚡⚡⚡ ~1-2s |
| **Qualidade** | ⭐⭐⭐⭐⭐ Excelente |
| **Custo** | 💰 Free tier → Pago |
| **Offline** | ❌ Requer internet |
| **SQL Queries** | ⭐⭐⭐⭐⭐ Muito bom |
| **RAG** | ⭐⭐⭐⭐⭐ Excelente |

### Llama 3.2 (3B) via Ollama

| Métrica | Valor |
|---------|-------|
| **Velocidade** | ⚡⚡ ~5-10s (CPU) |
| **Qualidade** | ⭐⭐⭐ Bom |
| **Custo** | 💰 Gratuito sempre |
| **Offline** | ✅ Funciona offline |
| **SQL Queries** | ⭐⭐⭐ Razoável |
| **RAG** | ⭐⭐⭐ Bom |

---

## 🎛️ Funcionamento do Sistema

### Componentes

1. **LLMFallbackManager** - Gerencia fallback
2. **LLM para Chat** - Agente SQL e RAG
3. **LLM para Embeddings** - Busca vetorial

### Fluxo de Execução

```python
from src.llm_fallback import get_llm_manager

# Obter manager
manager = get_llm_manager()

# Obter LLM (tenta Gemini, depois Ollama)
llm, provider = manager.get_chat_llm()

# Obter embeddings (tenta Gemini, depois HuggingFace)
embeddings, provider = manager.get_embeddings()

# Verificar status
status = manager.get_status()
```

### Embeddings Fallback

**Gemini Embeddings** → **HuggingFace Local**

```
┌──────────────────────────┐
│  Google Gemini           │
│  models/embedding-001    │
└────────┬─────────────────┘
         │
         ├─ Disponível → Usa ✅
         │
         └─ Indisponível ↓
┌──────────────────────────┐
│  HuggingFace Local       │
│  all-MiniLM-L6-v2        │
└────────┬─────────────────┘
         │
         └─ Usa (CPU local) 🤗
```

---

## 📱 Interface do Usuário

### Status na Sidebar

A sidebar mostra o status dos LLMs:

```
🤖 Status dos LLMs
─────────────────────────
Provedor Preferido: auto

Google Gemini:
✅ Disponível (API key configurada)

Ollama (Local):
❌ Indisponível (servidor não rodando)

💡 Como instalar Ollama
└─ brew install ollama
└─ ollama serve
└─ ollama pull llama3.2:3b
```

### Indicadores Durante Uso

**Usando Gemini:**
```
✅ Usando Google Gemini
✅ Embeddings: Google Gemini
```

**Usando Ollama (Fallback):**
```
🦙 Usando Llama local (Ollama)
🤗 Embeddings: HuggingFace local
```

**Falha:**
```
⚠️ Gemini falhou: 429 Quota exceeded
🦙 Usando Llama local (Ollama)
```

---

## 🧪 Testar o Sistema

### Teste 1: Gemini Funcionando

```bash
# Configurar API key
echo 'GOOGLE_API_KEY = "sua-chave"' >> .streamlit/secrets.toml

# Rodar app
poetry run streamlit run app.py

# Ir para página "💬 Agente LLM"
# Verificar sidebar: ✅ Usando Google Gemini
```

### Teste 2: Fallback para Ollama

```bash
# 1. Remover/comentar API key
# GOOGLE_API_KEY = ""

# 2. Iniciar Ollama
ollama serve

# 3. Rodar app
poetry run streamlit run app.py

# Verificar sidebar: 🦙 Usando Llama local (Ollama)
```

### Teste 3: Ambos Disponíveis

```bash
# 1. Configurar API key
GOOGLE_API_KEY = "sua-chave"

# 2. Iniciar Ollama também
ollama serve

# 3. App usa Gemini (preferência)
# 4. Se Gemini falhar, usa Ollama automaticamente
```

---

## 🔧 Troubleshooting

### Problema: "Nenhum LLM disponível"

**Causa:** Nem Gemini nem Ollama estão funcionando

**Solução:**
1. Verificar API key do Gemini em `secrets.toml`
2. OU instalar e rodar Ollama:
   ```bash
   brew install ollama
   ollama serve
   ollama pull llama3.2:3b
   ```

### Problema: Ollama não inicia

**Sintomas:**
```
❌ Ollama: Servidor não está rodando
```

**Soluções:**

1. **Verificar se está instalado:**
   ```bash
   ollama --version
   ```

2. **Iniciar servidor:**
   ```bash
   ollama serve
   ```

3. **Verificar se está rodando:**
   ```bash
   curl http://localhost:11434/api/tags
   ```

4. **Verificar modelos instalados:**
   ```bash
   ollama list
   ```

5. **Baixar modelo se necessário:**
   ```bash
   ollama pull llama3.2:3b
   ```

### Problema: Ollama lento

**Causas possíveis:**
- Modelo muito grande para CPU
- Pouca RAM disponível

**Soluções:**
1. Usar modelo menor:
   ```bash
   ollama pull llama3.2:1b  # 1GB vs 3GB
   ```

2. Configurar para usar GPU (se disponível):
   ```bash
   # Ollama usa GPU automaticamente se disponível
   # Verificar: ollama run llama3.2:3b "test"
   ```

### Problema: Embeddings lentos

**Sintoma:** Primeira execução demora muito

**Causa:** HuggingFace baixa modelo (~100MB) na primeira vez

**Solução:**
- É normal! Próximas execuções são rápidas
- Modelo é cached localmente

**Acelerar:**
```python
# Pré-baixar modelo
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('all-MiniLM-L6-v2')
```

---

## 💡 Dicas de Uso

### Quando Usar Cada Um

**Use Gemini quando:**
- ✅ Tem API key disponível
- ✅ Quer melhor qualidade
- ✅ Precisa de velocidade
- ✅ Está em produção

**Use Ollama quando:**
- ✅ Não tem API key
- ✅ Quota do Gemini esgotou
- ✅ Quer trabalhar offline
- ✅ Privacidade é crítica
- ✅ Desenvolvimento/teste

### Performance Tips

**Para Gemini:**
- Configure cache (já implementado)
- Use modelos flash (mais rápido)
- Monitore quota

**Para Ollama:**
- Use modelo menor para teste (1b)
- Use modelo maior para produção (8b)
- Considere GPU se disponível
- Monitore uso de RAM

### Custos

**Gemini:**
- Free tier: ~60 requests/min
- Paid: $0.35/1M tokens (muito barato)

**Ollama:**
- Totalmente gratuito
- Custo: hardware (CPU/RAM/GPU)

---

## 📊 Monitoramento

### Logs do Sistema

O sistema exibe logs úteis:

```
[Sidebar]
✅ Usando Google Gemini
📊 Estatísticas: 15 chamadas de API economizadas
💾 Taxa de acerto: 83.33%

[Status dos LLMs]
Provedor Preferido: auto

Google Gemini:
✅ Disponível (API key configurada)

Ollama (Local):
✅ Disponível (servidor rodando)
Modelos instalados: 2
• llama3.2:3b
• llama3.1:8b
```

### Métricas

**Cache Embeddings:**
- Total cache hits
- Total cache misses
- Hit rate
- API calls saved

**LLM Provider:**
- Provider atual
- Gemini disponível?
- Ollama disponível?
- Modelos instalados

---

## 🎯 Casos de Uso

### Caso 1: Desenvolvimento Local

```toml
# .streamlit/secrets.toml
LLM_PROVIDER = "ollama"
OLLAMA_MODEL = "llama3.2:3b"
```

**Benefícios:**
- Não gasta quota do Gemini
- Trabalha offline
- Testes ilimitados

### Caso 2: Produção

```toml
LLM_PROVIDER = "auto"
GOOGLE_API_KEY = "sua-chave-producao"
OLLAMA_MODEL = "llama3.2:3b"  # Backup
```

**Benefícios:**
- Melhor qualidade (Gemini)
- Fallback automático se quota esgotar
- Resiliência

### Caso 3: Apenas Gemini

```toml
LLM_PROVIDER = "gemini"
GOOGLE_API_KEY = "sua-chave"
```

**Benefícios:**
- Força usar Gemini
- Erro se não disponível
- Controle total

---

## 📚 Recursos Adicionais

### Documentação Ollama

- Site: https://ollama.ai
- Modelos: https://ollama.ai/library
- GitHub: https://github.com/ollama/ollama

### Modelos Recomendados

**Para AquaGuard:**
1. **llama3.2:3b** - Melhor balance
2. **llama3.1:8b** - Melhor qualidade
3. **mistral:7b** - Alternativa boa

**Baixar:**
```bash
ollama pull llama3.2:3b
ollama pull llama3.1:8b
ollama pull mistral:7b
```

---

## 🎉 Resumo

### O Que Você Ganha

✅ **Resiliência** - App funciona mesmo sem Gemini
✅ **Economia** - Não gasta quota em desenvolvimento
✅ **Privacidade** - Opção de rodar 100% local
✅ **Flexibilidade** - Escolhe qual LLM usar
✅ **Fallback Automático** - Sem configuração manual

### Como Começar

**Opção Simples (Gemini):**
```bash
# 1. Configurar API key
echo 'GOOGLE_API_KEY = "sua-chave"' >> .streamlit/secrets.toml

# 2. Rodar
poetry run streamlit run app.py
```

**Opção Completa (Gemini + Ollama):**
```bash
# 1. Instalar Ollama
brew install ollama

# 2. Baixar modelo
ollama pull llama3.2:3b

# 3. Iniciar servidor
ollama serve

# 4. Configurar app
echo 'GOOGLE_API_KEY = "sua-chave"' >> .streamlit/secrets.toml
echo 'LLM_PROVIDER = "auto"' >> .streamlit/secrets.toml

# 5. Rodar
poetry run streamlit run app.py
```

---

**Agora você tem um sistema de LLM robusto e resiliente! 🚀🦙**
