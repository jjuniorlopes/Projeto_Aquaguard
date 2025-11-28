# 🚀 Agente LLM - Início Rápido (5 minutos)

## Passo 1: Configurar API Key (2 minutos)

### Opção A: Google Gemini (Recomendado)

```bash
# 1. Obter chave em: https://aistudio.google.com/
# 2. Adicionar ao arquivo de configuração
cat >> .streamlit/secrets.toml << EOF
GOOGLE_API_KEY = "sua-chave-aqui"
LLM_PROVIDER = "auto"
EOF
```

### Opção B: Ollama (Sem API key, 100% local)

```bash
# MacOS
brew install ollama
ollama serve &
ollama pull llama3.2:3b

# Linux
curl -fsSL https://ollama.ai/install.sh | sh
ollama serve &
ollama pull llama3.2:3b
```

---

## Passo 2: Executar Aplicação (1 minuto)

```bash
# Rodar Streamlit
poetry run streamlit run app.py

# Abrir no navegador (automático)
# Ou manualmente: http://localhost:8501
```

---

## Passo 3: Testar o Agente (2 minutos)

### No Streamlit:

1. Clicar em **"💬 Agente LLM Especialista"** na sidebar
2. Aguardar inicialização (5-10 segundos)
3. Fazer uma pergunta!

### Perguntas de Teste Rápido:

**Teste SQL (Dados):**
```
Quantos registros de sensores temos?
```

**Teste RAG (Documentos):**
```
Qual o limite de H2S segundo a NR-15?
```

**Teste Integrado:**
```
Os níveis de H2S estão dentro dos padrões da CONAMA?
```

---

## 🎉 Pronto!

Você tem um agente LLM funcionando em 5 minutos!

### Próximos Passos:

- 📖 Ler [AGENTE_LLM_GUIA_USO.md](AGENTE_LLM_GUIA_USO.md) para exemplos avançados
- 🔧 Configurar Ollama para fallback offline
- 🧪 Executar testes: `poetry run python scripts/test_llm_agent.py`

---

## ⚡ Comandos Rápidos

```bash
# Testar conexão com banco
poetry run python src/database_connector.py

# Rodar app principal
poetry run streamlit run app.py

# Rodar testes do agente
poetry run python scripts/test_llm_agent.py

# Ver status do Ollama (se instalado)
ollama list
```

---

## 🆘 Problemas Comuns

### "Nenhum LLM disponível"

```bash
# Verificar se API key está configurada
grep GOOGLE_API_KEY .streamlit/secrets.toml

# OU instalar Ollama
brew install ollama && ollama serve
```

### "Quota exceeded" (Gemini)

```bash
# Aguardar reset (meia-noite PT)
# OU usar Ollama como backup (automático se configurado)
```

### Aplicação não inicia

```bash
# Verificar Poetry
poetry --version

# Reinstalar dependências
poetry install
```

---

**Tempo total: ~5 minutos** ⏱️

**Suporte completo:** [AGENTE_LLM_GUIA_USO.md](AGENTE_LLM_GUIA_USO.md)
