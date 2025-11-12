# AquaGuard - Machine Learning & Data Science Project

Projeto de Machine Learning e Ciência de Dados para análise de leituras de sensores do sistema AquaGuard.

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

### Dashboard Interativo com Streamlit

Inicie o dashboard web interativo:

```bash
make streamlit
```

Ou diretamente:

```bash
poetry run streamlit run streamlit_app/app.py
```

O dashboard oferece:
- Visualização de KPIs em tempo real
- Gráficos de séries temporais
- Análise de distribuições
- Matriz de correlações
- Análise por local de coleta
- Exportação de dados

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

## Próximos Passos

1. Executar análise exploratória completa
2. Feature engineering
3. Preparação dos dados para modelagem
4. Treinamento de modelos de ML
5. Avaliação e otimização
6. Deploy do modelo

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

- **Python 3.9+**
- **Poetry**: Gerenciamento de dependências
- **Streamlit**: Dashboard interativo web
- **Pandas & NumPy**: Manipulação de dados
- **Plotly & Altair**: Visualização interativa
- **Matplotlib & Seaborn**: Visualização estática
- **Scikit-learn**: Machine Learning
- **XGBoost & LightGBM**: Gradient Boosting
- **MySQL Connector**: Conexão com banco de dados
- **Jupyter**: Notebooks interativos
- **Pytest**: Testes automatizados
- **Black, Flake8, Pylint**: Qualidade de código

## Autor

Engineering Manager - Data Science & Software Engineering
