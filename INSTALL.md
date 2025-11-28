# 📥 Guia de Instalação do AquaGuard

Instruções completas para instalar e executar o AquaGuard a partir do GitHub.

---

## ⏱️ Tempo estimado: 10-15 minutos

---

## 📋 Pré-requisitos

Antes de começar, certifique-se de ter:

- **Python 3.9 ou superior** ([Download](https://www.python.org/downloads/))
- **Git** instalado ([Download](https://git-scm.com/downloads))
- **Conexão com internet** (para baixar dependências)

---

## 🚀 Passo 1: Clonar o Repositório

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/aquaguard.git

# Entre no diretório do projeto
cd aquaguard
```

---

## 🐍 Passo 2: Instalar o Poetry

O Poetry é o gerenciador de dependências do projeto.

### MacOS / Linux

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### Windows (PowerShell)

```powershell
(Invoke-WebRequest -Uri https://install.python-poetry.org -UseBasicParsing).Content | py -
```

### Verificar instalação

```bash
poetry --version
```

Se o comando não for reconhecido, adicione o Poetry ao PATH:
- **MacOS/Linux**: `export PATH="$HOME/.local/bin:$PATH"`
- **Windows**: Adicionar `%APPDATA%\Python\Scripts` ao PATH

---

## 📦 Passo 3: Instalar Dependências

```bash
# Instalar todas as dependências do projeto
poetry install
```

Este comando irá:
- Criar automaticamente um ambiente virtual isolado
- Instalar todas as bibliotecas necessárias (pandas, streamlit, scikit-learn, etc.)
- Configurar o ambiente de desenvolvimento

---

## ⚙️ Passo 4: Configurar Variáveis de Ambiente

### 4.1. Copiar o arquivo de exemplo

```bash
# Criar diretório .streamlit se não existir
mkdir -p .streamlit

# Copiar arquivo de exemplo
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
```

### 4.2. Editar `.streamlit/secrets.toml`

**🎉 O banco de dados já está pré-configurado no código!**

Você pode executar a aplicação sem configurar o banco de dados. As credenciais já estão integradas no sistema.

**Para usar o Agente LLM** (opcional), abra o arquivo `.streamlit/secrets.toml` e adicione apenas:

```toml
# ================================
# CONFIGURAÇÃO DO LLM (OPCIONAL)
# ================================

# Opção 1: Google Gemini (Recomendado - Grátis até 1500 req/dia)
GOOGLE_API_KEY = "sua-chave-google-aqui"  # Obter em: https://aistudio.google.com/

# Opção 2: Ollama (Local - 100% offline)
# Não precisa de API key, mas precisa instalar Ollama separadamente
# Instruções em: LLM_FALLBACK_GUIDE.md

# Configuração automática (tenta Google primeiro, depois Ollama)
LLM_PROVIDER = "auto"
```

**Nota:** Se você quiser usar um banco de dados diferente, pode adicionar a configuração do MySQL ao arquivo `secrets.toml` (veja `.streamlit/secrets.toml.example` para o formato).

### 4.3. Obter API Key do Google Gemini (Opcional, mas recomendado)

Para usar o **Agente LLM Especialista**:

1. Acesse: [https://aistudio.google.com/](https://aistudio.google.com/)
2. Faça login com sua conta Google
3. Clique em **"Get API Key"** → **"Create API Key"**
4. Copie a chave e cole em `GOOGLE_API_KEY` no arquivo `secrets.toml`

**Limite Gratuito:** 1500 requisições/dia (suficiente para uso normal)

### 4.4. Alternativa: Usar Ollama (100% Local)

Se preferir não usar API externa:

**MacOS:**
```bash
brew install ollama
ollama serve &
ollama pull llama3.2:3b
```

**Linux:**
```bash
curl -fsSL https://ollama.ai/install.sh | sh
ollama serve &
ollama pull llama3.2:3b
```

**Windows:**
- Baixar instalador em: [https://ollama.ai/download](https://ollama.ai/download)
- Executar e seguir instruções

---

## ✅ Passo 5: Verificar Instalação

### 5.1. Testar conexão com banco de dados

```bash
poetry run python src/database_llm.py
```

Você deve ver:
```
✅ Conexão estabelecida com sucesso!
📊 Primeiras 5 linhas:
   ID  TEMPERATURA  PH  ...
```

### 5.2. Testar dependências do Python

```bash
poetry run python -c "import streamlit, pandas, sklearn, plotly; print('✅ Todas as dependências OK!')"
```

---

## 🎉 Passo 6: Executar a Aplicação

### Opção 1: Aplicação Unificada (Recomendado)

```bash
poetry run streamlit run app.py
```

Ou usando o Makefile:
```bash
make streamlit
```

A aplicação será aberta automaticamente no navegador em: **http://localhost:8501**

### Opção 2: Dashboard ML Específico

```bash
poetry run streamlit run streamlit_app/app_ml.py
```

---

## 📱 Usando a Aplicação

Após executar, você terá acesso a 6 páginas:

### 1. 📊 Dashboard
- KPIs em tempo real
- Gráficos de séries temporais
- Análise por local de coleta

### 2. 🤖 Machine Learning
- **Previsão de H₂S** (concentração em ppm)
- **Previsão de PAS** (impacto na saúde humana)
- **Classificação de Risco** (Baixo/Moderado/Alto)
- **Métricas R²**: Visualização de desempenho dos modelos
- **Simuladores**: Cenários "E se?"

### 3. 💬 Agente LLM Especialista
- Perguntas em linguagem natural sobre dados
- Consulta a normas técnicas (NR-15, CONAMA 357)
- Geração de visualizações e rankings
- Memória conversacional

### 4. 🏆 Ranking Saneamento
- Top 10 melhores/piores municípios
- Análise por indicador

### 5. 🔬 Correlação Saneamento
- Matriz de correlação entre indicadores
- Análise de padrões

### 6. ℹ️ Sobre
- Informações do projeto
- Metodologia e referências

---

## 🆘 Problemas Comuns

### 1. "Command not found: poetry"

**Solução:**
```bash
# MacOS/Linux
export PATH="$HOME/.local/bin:$PATH"

# Ou reinstalar
curl -sSL https://install.python-poetry.org | python3 -
```

### 2. "Access denied for user 'aquagard'"

**Solução:** Verifique a senha do banco de dados em `.streamlit/secrets.toml`

### 3. "GOOGLE_API_KEY not found"

**Solução:**
- Opção A: Obter chave em [https://aistudio.google.com/](https://aistudio.google.com/)
- Opção B: Instalar Ollama (veja Passo 4.4)
- Opção C: Ignorar (as outras páginas funcionarão normalmente)

### 4. "ModuleNotFoundError: No module named 'streamlit'"

**Solução:**
```bash
# Certifique-se de estar usando Poetry
poetry install

# Execute sempre com poetry run
poetry run streamlit run app.py
```

### 5. Porta 8501 já em uso

**Solução:**
```bash
# Matar processo usando a porta
lsof -ti:8501 | xargs kill -9

# Ou usar outra porta
poetry run streamlit run app.py --server.port 8502
```

---

## 📚 Documentação Adicional

Após a instalação, consulte:

- **[README.md](README.md)** - Visão geral do projeto
- **[AGENTE_LLM_GUIA_USO.md](AGENTE_LLM_GUIA_USO.md)** - Guia completo do Agente LLM
- **[AGENTE_LLM_QUICKSTART.md](AGENTE_LLM_QUICKSTART.md)** - Início rápido do LLM (5 min)
- **[LLM_FALLBACK_GUIDE.md](LLM_FALLBACK_GUIDE.md)** - Configuração Gemini/Ollama
- **[PHASE6_IMPLEMENTATION_SUMMARY.md](PHASE6_IMPLEMENTATION_SUMMARY.md)** - Detalhes técnicos do LLM

---

## 🧪 Testes (Opcional)

Para verificar que tudo está funcionando:

```bash
# Testar agente LLM
poetry run python scripts/test_llm_agent.py

# Testar cache de embeddings
poetry run python test_embedding_cache.py

# Executar todos os testes
poetry run pytest
```

---

## 🔄 Atualizações Futuras

Para atualizar o projeto quando houver novas versões:

```bash
# Buscar atualizações
git pull origin master

# Atualizar dependências
poetry install

# Limpar cache do Streamlit
poetry run streamlit cache clear
```

---

## 🤝 Suporte

Se encontrar problemas:

1. Verifique a seção **"Problemas Comuns"** acima
2. Consulte a documentação específica (links acima)
3. Abra uma issue no GitHub com:
   - Sistema operacional
   - Versão do Python (`python --version`)
   - Mensagem de erro completa
   - Comando que executou

---

## ✅ Checklist de Instalação

- [ ] Python 3.9+ instalado
- [ ] Git instalado
- [ ] Repositório clonado
- [ ] Poetry instalado e funcionando
- [ ] Dependências instaladas (`poetry install`)
- [ ] Arquivo `.streamlit/secrets.toml` criado e configurado
- [ ] Senha do banco de dados configurada
- [ ] (Opcional) API Key do Google Gemini configurada
- [ ] Teste de conexão executado com sucesso
- [ ] Aplicação executada com `poetry run streamlit run app.py`

---

**🎉 Parabéns! Você está pronto para usar o AquaGuard!**

Execute: `poetry run streamlit run app.py` e explore as funcionalidades! 🚀
