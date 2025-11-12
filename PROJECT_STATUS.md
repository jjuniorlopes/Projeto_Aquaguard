# Status do Projeto AquaGuard

**Data de Inicialização**: 2025-10-24
**Versão Atual**: 0.1.0
**Status**: Configuração Completa - Pronto para Desenvolvimento

---

## Resumo Executivo

Projeto de Machine Learning e Ciência de Dados para análise de leituras de sensores de qualidade da água do sistema AquaGuard. A infraestrutura foi completamente configurada e testada com sucesso.

---

## Ambiente Técnico

### Gerenciamento de Dependências
- **Ferramenta**: Poetry 2.1.4
- **Python**: 3.12.8
- **Ambiente Virtual**: Criado automaticamente pelo Poetry
- **Pacotes Instalados**: 140

### Principais Bibliotecas

#### Ciência de Dados
- pandas 2.3.3
- numpy 1.26.4
- scipy 1.16.2

#### Visualização
- matplotlib 3.10.7
- seaborn 0.13.2
- plotly 5.24.1

#### Machine Learning
- scikit-learn 1.7.2
- xgboost 2.1.4
- lightgbm 4.6.0

#### Banco de Dados
- mysql-connector-python 8.4.0

#### Apresentação e Dashboards
- streamlit 1.50.0
- plotly-express 0.4.1
- altair 5.5.0

#### Desenvolvimento
- jupyter 1.1.1
- notebook 7.4.7
- ipykernel 6.31.0
- black 23.12.1
- flake8 7.3.0
- pylint 3.3.9
- pytest 7.4.4

---

## Conexão com Banco de Dados

### Status: TESTADA E FUNCIONANDO

**Servidor**: rhmysqlsrv02.redehost.com.br
**Banco**: aquagard
**Versão MySQL**: 5.5.5-10.1.48-MariaDB
**Tabela Principal**: sensores_leituras

### Estrutura dos Dados

**Total de Registros**: Dinâmico (crescendo continuamente)
**Total de Colunas**: 12

| Campo | Tipo | Descrição |
|-------|------|-----------|
| ID | int | Chave primária |
| DATA_REGISTRO | datetime | Timestamp da medição |
| DATA_ENVIO | varchar(255) | Timestamp do envio |
| TEMPERATURA | double | Temperatura em °C |
| PH | double | Potencial Hidrogeniônico |
| H2S | double | Sulfeto de Hidrogênio |
| VEL_VENTO | double | Velocidade do vento |
| PAS | double | Pressão Arterial Sistólica |
| PAD | double | Pressão Arterial Diastólica |
| OD_SAT | double | Oxigênio Dissolvido (%) |
| OD_MGL | double | Oxigênio Dissolvido (mg/L) |
| LOCAL | varchar(255) | Ponto de coleta |

### Exemplo de Dados

```
TEMPERATURA: 29.63 - 31.76 °C
PH: 4.56 - 5.09
H2S: 1.96 - 8.28
OD_SAT: 41.00 - 49.88 %
OD_MGL: 2.10 - 2.99 mg/L
LOCAL: PONTO A
```

---

## Estrutura de Arquivos

```
aquaguard/
├── config/                    # Configurações
│   ├── __init__.py
│   └── database.py           # Credenciais MySQL
│
├── src/                      # Código fonte
│   ├── __init__.py
│   └── database_connector.py # Conexão MySQL
│
├── notebooks/                # Jupyter notebooks
│   └── 01_exploratory_data_analysis.ipynb
│
├── data/                     # Dados
│   ├── raw/                  # Dados brutos
│   └── processed/            # Dados processados
│
├── models/                   # Modelos salvos
│
├── docs/                     # Documentação
│   ├── DATA_DICTIONARY.md    # Dicionário de dados
│   ├── GETTING_STARTED.md    # Guia de início
│   └── PROJECT_STATUS.md     # Este arquivo
│
├── pyproject.toml            # Configuração Poetry
├── poetry.lock               # Lock de dependências
├── Makefile                  # Comandos úteis
├── .gitignore                # Exclusões Git
├── .env.example              # Exemplo de variáveis de ambiente
└── README.md                 # Documentação principal
```

---

## Ferramentas Disponíveis

### DatabaseConnector (src/database_connector.py)

Classe completa para gerenciar conexões MySQL:

**Métodos principais**:
- `connect()` - Estabelece conexão
- `disconnect()` - Encerra conexão
- `fetch_data(query)` - Executa query e retorna DataFrame
- `get_table_info(table_name)` - Retorna estrutura da tabela
- `get_all_sensors_data(limit)` - Carrega dados dos sensores
- `get_sample_data(n)` - Retorna amostra de dados

**Context Manager**: Suporta `with` statement para gerenciamento automático de conexão

### Makefile

Comandos disponíveis:
```bash
make install    # Instalar dependências
make test-db    # Testar conexão com banco
make notebook   # Iniciar Jupyter
make format     # Formatar código
make lint       # Verificar qualidade
make test       # Executar testes
make clean      # Limpar temporários
make help       # Mostrar ajuda
```

---

## Próximos Passos Recomendados

### Imediato (Hoje)
1. Executar análise exploratória no Jupyter Notebook
2. Entender distribuições das variáveis
3. Identificar valores faltantes e outliers

### Curto Prazo (Esta Semana)
1. Análise de correlações
2. Análise temporal dos dados
3. Feature engineering inicial
4. Definir problema de ML específico

### Médio Prazo (Próximas 2 Semanas)
1. Preparação de dados para modelagem
2. Baseline models
3. Otimização de hiperparâmetros
4. Avaliação de modelos

### Longo Prazo (Próximo Mês)
1. Deploy do modelo
2. API de predição
3. Dashboard de monitoramento
4. Documentação final

---

## Problemas de ML Sugeridos

### 1. Classificação de Qualidade da Água
- **Objetivo**: Classificar água como boa/ruim segundo CONAMA
- **Target**: Criado a partir de OD_SAT, PH
- **Algoritmos**: Random Forest, XGBoost, LightGBM

### 2. Predição de Oxigênio Dissolvido
- **Objetivo**: Prever OD_SAT ou OD_MGL
- **Target**: OD_SAT ou OD_MGL
- **Algoritmos**: Regressão Linear, Ridge, Gradient Boosting

### 3. Detecção de Anomalias
- **Objetivo**: Identificar leituras suspeitas
- **Método**: Unsupervised Learning
- **Algoritmos**: Isolation Forest, Autoencoder

### 4. Análise de Séries Temporais
- **Objetivo**: Prever tendências futuras
- **Features**: Dados temporais
- **Algoritmos**: ARIMA, Prophet, LSTM

---

## Checklist de Configuração

- [x] Poetry instalado e configurado
- [x] Ambiente virtual criado
- [x] Dependências instaladas (140 pacotes)
- [x] Conexão com MySQL testada
- [x] Estrutura de diretórios criada
- [x] DatabaseConnector implementado
- [x] Notebook EDA criado
- [x] Makefile com comandos úteis
- [x] Documentação completa
- [x] .gitignore configurado
- [x] pyproject.toml configurado
- [ ] Git repository inicializado (opcional)
- [ ] Primeiro commit (opcional)

---

## Como Começar AGORA

```bash
# 1. Ativar ambiente Poetry
poetry shell

# 2. Testar conexão com banco
make test-db

# 3. Abrir Jupyter Notebook
make notebook

# 4. Explorar os dados no notebook:
#    notebooks/01_exploratory_data_analysis.ipynb
```

---

## Observações Importantes

### Qualidade dos Dados (Primeiras Observações)

**Potenciais Problemas Identificados**:
1. PH está abaixo do ideal (4.56-5.09, ideal: 6.0-9.0)
2. OD_SAT está baixo (41-49%, ideal: >80%)
3. H2S detectável (tóxico, não deveria ser detectável)
4. Possível inconsistência: PAS/PAD parecem ser pressão atmosférica, não arterial

**Ações Recomendadas**:
- Validar unidades de medida com equipe técnica
- Confirmar significado de PAS/PAD
- Investigar por que OD_SAT está baixo
- Analisar padrões de H2S

---

## Contatos e Recursos

**Documentação**:
- [README.md](README.md) - Documentação principal
- [GETTING_STARTED.md](docs/GETTING_STARTED.md) - Guia de início
- [DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md) - Dicionário de dados

**Ferramentas**:
- Poetry: https://python-poetry.org/
- Pandas: https://pandas.pydata.org/
- Scikit-learn: https://scikit-learn.org/

---

**Status Final**: PRONTO PARA DESENVOLVIMENTO

O ambiente está completamente configurado e testado. Você pode iniciar a análise exploratória de dados imediatamente.
