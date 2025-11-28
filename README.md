# AquaGuard - Machine Learning & Data Science Project

Projeto de Machine Learning e Ciência de Dados para análise de leituras de sensores do sistema AquaGuard.

## 🚀 Instalação Rápida

**Primeira vez usando o projeto?** Siga o guia completo: **[INSTALL.md](INSTALL.md)**

```bash
# Clone e entre no diretório
git clone https://github.com/seu-usuario/aquaguard.git
cd aquaguard

# Instale Poetry e dependências
curl -sSL https://install.python-poetry.org | python3 -
poetry install

# Configure .streamlit/secrets.toml (copie de secrets.toml.example)
cp .streamlit/secrets.toml.example .streamlit/secrets.toml
# Edite o arquivo e adicione suas credenciais

# Execute a aplicação
poetry run streamlit run app.py
```

**Tempo estimado:** 10-15 minutos | **[Guia Completo de Instalação →](INSTALL.md)**

---

## Estrutura do Projeto

```
aquaguard/
│
├── config/                 # Configurações do projeto
│   ├── __init__.py
│   └── database.py        # Credenciais e config do banco de dados
│
├── data/                  # Dados do projeto
│   ├── raw/              # Dados brutos extraídos do banco
│   └── processed/        # Dados processados para ML
│
├── notebooks/            # Jupyter notebooks para análise
│   └── 01_exploratory_data_analysis.ipynb
│
├── src/                  # Código fonte do projeto
│   ├── __init__.py
│   └── database_connector.py  # Módulo de conexão com MySQL
│
├── models/              # Modelos treinados salvos
│
├── .gitignore
├── pyproject.toml      # Configuração Poetry e dependências
├── poetry.lock         # Lock file do Poetry
└── README.md           # Este arquivo
```

## Configuração do Ambiente

Este projeto utiliza **Poetry** para gerenciamento de dependências e ambientes virtuais.

### Pré-requisitos

- Python 3.9+
- Poetry instalado ([instruções de instalação](https://python-poetry.org/docs/#installation))

### 1. Instalar Poetry (se ainda não tiver)

```bash
curl -sSL https://install.python-poetry.org | python3 -
```

### 2. Instalar dependências do projeto

```bash
poetry install
```

Este comando irá:
- Criar automaticamente um ambiente virtual
- Instalar todas as dependências do projeto
- Instalar as dependências de desenvolvimento (pytest, black, flake8, etc.)

### 3. Ativar o ambiente virtual

```bash
poetry shell
```

Ou execute comandos diretamente com `poetry run`:

```bash
poetry run python src/database_connector.py
```

### 4. Configuração do Banco de Dados

As credenciais do banco de dados estão configuradas em `config/database.py`:

- **Host**: rhmysqlsrv02.redehost.com.br
- **Usuário**: aquagard
- **Banco**: aquagard
- **Porta**: 3306
- **Tabela principal**: sensores_leituras

## Como Usar

### Testar Conexão com Banco de Dados

```bash
poetry run python src/database_connector.py
```

Este script irá:
- Conectar ao banco de dados
- Mostrar a estrutura da tabela `sensores_leituras`
- Exibir uma amostra dos dados

### Dashboards Interativos com Streamlit

O projeto oferece **dois dashboards** Streamlit:

#### 1. Dashboard Básico (Visualização de Dados)
```bash
make streamlit
```
Ou diretamente:
```bash
poetry run streamlit run streamlit_app/app.py
```

Oferece:
- Visualização de KPIs em tempo real
- Gráficos de séries temporais
- Análise de distribuições
- Matriz de correlações
- Análise por local de coleta
- Exportação de dados

#### 2. Dashboard ML/AI (Machine Learning + LLM Agent) ⭐ NOVO
```bash
make streamlit-ml
```
Ou diretamente:
```bash
poetry run streamlit run streamlit_app/app_ml.py
```

**IMPORTANTE**: Configure `.streamlit/secrets.toml` antes de usar (copie de `.streamlit/secrets.toml.example`)

Oferece:
- **Machine Learning**:
  - Previsão de concentração de H₂S (regressão)
  - Previsão de impactos na saúde (PAS/PAD)
  - Classificação de risco para vida aquática
  - Simuladores "E se?" para cenários preditivos
- **🤖 LLM Agent Especialista** (Fase 6 - Completa):
  - 🗄️ **Text-to-SQL**: Perguntas em linguagem natural sobre dados
  - 📚 **RAG**: Consulta a normas técnicas (NR-15, CONAMA 357)
  - 🧠 **IA Generativa**: Google Gemini 2.5 Flash + Ollama (fallback)
  - 💾 **Cache Inteligente**: Reduz custos de API em 80-90%
  - 🔄 **Fallback Automático**: Resiliência com LLM local
  - 💬 **Memória Conversacional**: Contexto das últimas 5 interações
  - 📊 **Visualizações**: Gera JSON para gráficos e rankings
  - 📚 **Citações**: Referências automáticas aos documentos

  **Documentação completa:** [AGENTE_LLM_GUIA_USO.md](AGENTE_LLM_GUIA_USO.md)

### Análise Exploratória de Dados

Abra o Jupyter Notebook:

```bash
poetry run jupyter notebook notebooks/01_exploratory_data_analysis.ipynb
```

O notebook inclui:
- Conexão com o banco de dados
- Carregamento dos dados
- Análise descritiva
- Visualizações
- Detecção de outliers
- Salvamento dos dados processados

## Módulos Disponíveis

### DatabaseConnector

Classe para gerenciar conexões e queries ao banco MySQL:

```python
from src.database_connector import DatabaseConnector

# Usando context manager (recomendado)
with DatabaseConnector() as db:
    # Obter informações da tabela
    table_info = db.get_table_info('sensores_leituras')

    # Carregar dados
    df = db.get_all_sensors_data()

    # Executar query personalizada
    custom_df = db.fetch_data("SELECT * FROM sensores_leituras WHERE ...")
```

## 📊 Status de Implementação

| Fase | Descrição | Status | Progresso |
|------|-----------|--------|-----------|
| **1** | Extração de Dados | ✅ Completo | 100% |
| **2** | EDA (Análise Exploratória) | ✅ Completo | 100% |
| **3** | Feature Engineering | ✅ Completo | 100% |
| **4** | Modelos ML | ✅ Completo | 100% |
| **5** | Dashboards | ✅ Completo | 100% |
| **6** | Agente LLM | ✅ Completo | 90% |
| **7** | Testes | 📋 Planejado | 0% |
| **8** | Deploy | 📋 Planejado | 0% |

**Progresso Geral:** 5/8 fases completas (62.5%)

### Documentação Disponível

- 📘 [PHASE1_IMPLEMENTATION_SUMMARY.md](PHASE1_IMPLEMENTATION_SUMMARY.md) - Extração de Dados
- 📘 [PHASE2_IMPLEMENTATION_SUMMARY.md](PHASE2_IMPLEMENTATION_SUMMARY.md) - Análise Exploratória
- 📘 [PHASE3_IMPLEMENTATION_SUMMARY.md](PHASE3_IMPLEMENTATION_SUMMARY.md) - Engenharia de Features
- 📘 [PHASE4_IMPLEMENTATION_SUMMARY.md](PHASE4_IMPLEMENTATION_SUMMARY.md) - Modelos ML
- 📘 [PHASE5_IMPLEMENTATION_SUMMARY.md](PHASE5_IMPLEMENTATION_SUMMARY.md) - Dashboards
- 📘 [PHASE6_IMPLEMENTATION_SUMMARY.md](PHASE6_IMPLEMENTATION_SUMMARY.md) - Agente LLM ⭐
- 📗 [AGENTE_LLM_GUIA_USO.md](AGENTE_LLM_GUIA_USO.md) - Guia do Usuário LLM
- 📗 [LLM_FALLBACK_GUIDE.md](LLM_FALLBACK_GUIDE.md) - Configuração Gemini/Ollama

## Próximos Passos (Fase 7-8)

1. ✅ ~~Treinamento de modelos de ML~~ (Concluído)
2. ✅ ~~Implementação de dashboards~~ (Concluído)
3. ✅ ~~Agente LLM especialista~~ (Concluído)
4. 📋 **Testes abrangentes** (Fase 7)
5. 📋 **Deploy em produção** (Fase 8)

## Comandos Úteis do Poetry

```bash
# Adicionar nova dependência
poetry add nome-do-pacote

# Adicionar dependência de desenvolvimento
poetry add --group dev nome-do-pacote

# Atualizar dependências
poetry update

# Mostrar dependências instaladas
poetry show

# Executar testes
poetry run pytest

# Formatar código
poetry run black src/

# Verificar qualidade do código
poetry run flake8 src/
poetry run pylint src/

# Exportar para requirements.txt (se necessário)
poetry export -f requirements.txt --output requirements.txt --without-hashes
```

## Tecnologias Utilizadas

### Core
- **Python 3.9+**
- **Poetry**: Gerenciamento de dependências
- **MySQL & SQLAlchemy**: Banco de dados

### Data Science & ML
- **Pandas & NumPy**: Manipulação de dados
- **Scikit-learn**: Machine Learning (Random Forest, Gradient Boosting, SVM)
- **XGBoost & LightGBM**: Gradient Boosting avançado

### Visualização
- **Streamlit**: Dashboards interativos web
- **Plotly & Altair**: Visualização interativa
- **Matplotlib & Seaborn**: Visualização estática

### LLM & AI ⭐ NOVO
- **LangChain 0.3**: Framework para aplicações com LLM
- **Google Gemini 2.5 Flash**: Modelo de linguagem primário
- **Ollama (Llama 3.2)**: LLM local para fallback
- **FAISS 1.8**: Vector store para RAG e busca semântica
- **Sentence-Transformers**: Embeddings locais (fallback)
- **PyMuPDF**: Processamento de documentos PDF

### Desenvolvimento
- **Jupyter**: Notebooks interativos
- **Pytest**: Testes automatizados
- **Black, Flake8, Pylint**: Qualidade de código

## Autor

Engineering Manager - Data Science & Software Engineering
