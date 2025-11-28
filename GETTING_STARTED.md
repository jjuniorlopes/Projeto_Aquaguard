# 🚀 Começando com o AquaGuard

**Bem-vindo ao AquaGuard!** Este guia te ajudará a começar rapidamente.

---

## 📖 Qual documento ler?

### 🎯 Quero usar o sistema AGORA (5 minutos)
➡️ **[QUICKSTART.md](QUICKSTART.md)**
- Clone, instale, configure e execute
- Instruções mínimas
- Sem explicações técnicas

### 📥 Preciso de ajuda com instalação (10-15 minutos)
➡️ **[INSTALL.md](INSTALL.md)**
- Guia completo passo a passo
- Troubleshooting detalhado
- Verificações de funcionamento
- Suporte para Mac, Linux e Windows

### 🤖 Quero usar o Agente LLM (Inteligência Artificial)
➡️ **[AGENTE_LLM_QUICKSTART.md](AGENTE_LLM_QUICKSTART.md)** (5 minutos)
- Configurar Google Gemini OU Ollama
- Fazer perguntas em linguagem natural
- Consultar normas técnicas

➡️ **[AGENTE_LLM_GUIA_USO.md](AGENTE_LLM_GUIA_USO.md)** (completo)
- 10 exemplos práticos
- Funcionalidades avançadas
- Tips & tricks

### 📚 Quero entender o projeto todo
➡️ **[README.md](README.md)**
- Visão geral da arquitetura
- Tecnologias utilizadas
- Estrutura de código
- Comandos úteis

### 🔍 Procuro um documento específico
➡️ **[DOCS_INDEX.md](DOCS_INDEX.md)**
- Índice completo de 27 documentos
- Organizado por categoria
- Fluxos de leitura recomendados

---

## ⚡ Início Ultra-Rápido

**Pré-requisitos:** Git e Python 3.9+

```bash
# 1. Clone e entre no diretório
git clone https://github.com/seu-usuario/aquaguard.git
cd aquaguard

# 2. Instale Poetry e dependências
curl -sSL https://install.python-poetry.org | python3 -
poetry install

# 3. Configure secrets
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
nano .streamlit/secrets.toml  # Adicione senha do banco

# 4. Execute!
poetry run streamlit run app.py
```

**Pronto!** Acesse: http://localhost:8501 🎉

---

## 🎨 O que o AquaGuard faz?

### 📊 Dashboard
Visualize dados de sensores de qualidade da água em tempo real:
- KPIs: temperatura, pH, H₂S, oxigênio dissolvido
- Séries temporais
- Análise por local de coleta
- Exportação de dados

### 🤖 Machine Learning
Modelos preditivos treinados:
- **Previsão de H₂S**: Antecipa níveis tóxicos para vida aquática
- **Previsão de PAS**: Impactos na saúde humana
- **Classificação de Risco**: Baixo/Moderado/Alto
- **Métricas R²**: Visualização de desempenho dos modelos
- **Simuladores**: Cenários "E se?"

### 💬 Agente LLM Especialista ⭐
Inteligência artificial para perguntas e análises:
- **Text-to-SQL**: "Quantos registros temos?" → SQL automático
- **RAG**: "Qual o limite de H₂S segundo a NR-15?" → Consulta normas
- **Visualizações**: Gera gráficos e rankings automaticamente
- **Memória**: Lembra das últimas 5 interações
- **Citações**: Referencia documentos consultados

### 🏆 Ranking de Saneamento
Análise de indicadores municipais:
- Top 10 melhores/piores municípios
- Indicadores: água, esgoto, coleta de lixo
- Comparações e tendências

### 🔬 Correlação Saneamento
Matriz de correlações entre indicadores:
- Identifica padrões
- Heatmaps interativos
- Análise estatística

---

## 🔧 Comandos Úteis

```bash
# Executar aplicação
poetry run streamlit run app.py
# ou
make run

# Testar conexão com banco
poetry run python src/database_llm.py
# ou
make test-db

# Testar agente LLM
poetry run python scripts/test_llm_agent.py
# ou
make test-llm

# Ver todos os comandos
make help

# Ativar ambiente Poetry
poetry shell

# Limpar cache do Streamlit
Ctrl+C  # Para a aplicação
# Na interface: sidebar → "🔄 Limpar Cache"
```

---

## 🆘 Problemas Comuns

### ❌ "Access denied for user 'aquagard'"
**Causa:** Senha incorreta no arquivo de configuração  
**Solução:** 
1. Edite `.streamlit/secrets.toml`
2. Verifique a senha em `[mysql] password = "..."`
3. Solicite senha correta ao administrador

### ❌ "Command not found: poetry"
**Causa:** Poetry não está no PATH  
**Solução:**
```bash
export PATH="$HOME/.local/bin:$PATH"
# Adicione ao ~/.bashrc ou ~/.zshrc para permanência
```

### ❌ "GOOGLE_API_KEY not found"
**Causa:** Agente LLM precisa de API key  
**Solução 1 (Recomendado):** Obter chave em https://aistudio.google.com/  
**Solução 2:** Instalar Ollama (100% local):
```bash
# MacOS
brew install ollama && ollama serve && ollama pull llama3.2:3b

# Linux  
curl -fsSL https://ollama.ai/install.sh | sh
```

### ❌ "Port 8501 already in use"
**Causa:** Outra instância está rodando  
**Solução:**
```bash
# Matar processo
lsof -ti:8501 | xargs kill -9

# Ou usar outra porta
poetry run streamlit run app.py --server.port 8502
```

### ❌ "ModuleNotFoundError"
**Causa:** Dependências não instaladas  
**Solução:**
```bash
poetry install
# Sempre execute com: poetry run ...
```

---

## 📚 Estrutura de Documentação

```
aquaguard/
├── GETTING_STARTED.md       ⭐ VOCÊ ESTÁ AQUI
├── QUICKSTART.md            🚀 Início rápido (5 min)
├── INSTALL.md               📥 Instalação completa (15 min)
├── README.md                📖 Visão geral técnica
├── DOCS_INDEX.md            📚 Índice de 27 documentos
│
├── Agente LLM/
│   ├── AGENTE_LLM_QUICKSTART.md       ⚡ Início rápido
│   ├── AGENTE_LLM_GUIA_USO.md         📚 Guia completo
│   ├── LLM_FALLBACK_GUIDE.md          🔄 Gemini + Ollama
│   └── PHASE6_IMPLEMENTATION_SUMMARY.md 🔧 Detalhes técnicos
│
├── Cache & Performance/
│   ├── EMBEDDING_CACHE_GUIDE.md       💾 Sistema de cache
│   └── CACHE_QUICK_START.md           ⚡ Início rápido
│
└── Implementação/
    ├── PHASE1-6_IMPLEMENTATION_SUMMARY.md  📊 Fases do projeto
    ├── IMPLEMENTATION_STATUS.md            📈 Status global
    └── [outros 10+ documentos técnicos]
```

**💡 Dica:** Se estiver perdido, comece por [QUICKSTART.md](QUICKSTART.md)!

---

## ✅ Checklist de Primeiro Uso

- [ ] Python 3.9+ instalado (`python --version`)
- [ ] Git instalado (`git --version`)
- [ ] Repositório clonado
- [ ] Poetry instalado (`poetry --version`)
- [ ] Dependências instaladas (`poetry install`)
- [ ] Arquivo `.streamlit/secrets.toml` criado
- [ ] Senha do banco de dados configurada
- [ ] Aplicação executada com sucesso
- [ ] Acesso ao Dashboard funcionando
- [ ] (Opcional) API Key do Google Gemini configurada
- [ ] (Opcional) Ollama instalado para fallback

---

## 🎓 Próximos Passos

Após executar o sistema:

1. **Explore as 6 páginas** na sidebar
2. **Teste o Machine Learning** com os simuladores
3. **Configure o Agente LLM** ([AGENTE_LLM_QUICKSTART.md](AGENTE_LLM_QUICKSTART.md))
4. **Faça perguntas** em linguagem natural
5. **Exporte dados** para análises externas

---

## 🤝 Contribuindo

Quer contribuir com o projeto?

1. Leia [README.md](README.md) para entender a arquitetura
2. Consulte [IMPLEMENTATION_STATUS.md](IMPLEMENTATION_STATUS.md) para ver o status
3. Verifique fases não implementadas (Fase 7-8)
4. Siga os padrões de código (Black, Flake8, Pylint)

---

## 📞 Suporte

- **Documentação:** 27 arquivos .md disponíveis ([DOCS_INDEX.md](DOCS_INDEX.md))
- **Issues:** Abra no GitHub com detalhes completos
- **Dúvidas rápidas:** Consulte seção "Problemas Comuns" acima

---

**🎉 Pronto para começar!**

Execute `poetry run streamlit run app.py` e explore o AquaGuard! 💧🚀

---

Última atualização: 2025-11-26
