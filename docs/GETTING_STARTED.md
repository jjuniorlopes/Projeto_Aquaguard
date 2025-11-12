# Guia de Início Rápido - AquaGuard ML Project

## Visão Geral do Projeto

O projeto AquaGuard é uma iniciativa de Machine Learning e Ciência de Dados focada na análise de leituras de sensores de qualidade da água. O sistema monitora diversos parâmetros ambientais e de qualidade da água em tempo real.

## Status da Configuração

### Ambiente Configurado

- Poetry instalado e configurado
- Todas as dependências instaladas (140 pacotes)
- Ambiente virtual criado automaticamente
- Conexão com banco de dados MySQL testada e funcionando

### Dados Disponíveis

**Tabela**: `sensores_leituras`

**Total de colunas**: 12

**Variáveis disponíveis**:
- ID (chave primária)
- DATA_REGISTRO (timestamp)
- DATA_ENVIO (string)
- TEMPERATURA (°C)
- PH (acidez/alcalinidade)
- H2S (sulfeto de hidrogênio)
- VEL_VENTO (velocidade do vento)
- PAS (pressão arterial sistólica)
- PAD (pressão arterial diastólica)
- OD_SAT (oxigênio dissolvido - saturação %)
- OD_MGL (oxigênio dissolvido - mg/L)
- LOCAL (ponto de coleta)

## Primeiros Passos

### 1. Ativar o Ambiente Poetry

```bash
poetry shell
```

### 2. Explorar os Dados

#### Opção A: Via Script Python

```bash
poetry run python src/database_connector.py
```

Ou use o atalho do Makefile:

```bash
make test-db
```

#### Opção B: Via Jupyter Notebook

```bash
poetry run jupyter notebook notebooks/01_exploratory_data_analysis.ipynb
```

Ou use o atalho:

```bash
make notebook
```

### 3. Verificar Qualidade do Código

```bash
# Formatar código
make format

# Verificar lint
make lint

# Executar testes (quando houver)
make test
```

## Estrutura do Projeto

```
aquaguard/
├── config/                 # Configurações e credenciais
│   ├── database.py        # Config do MySQL
│   └── __init__.py
│
├── src/                   # Código fonte
│   ├── database_connector.py  # Classe para conexão MySQL
│   └── __init__.py
│
├── notebooks/             # Jupyter notebooks
│   └── 01_exploratory_data_analysis.ipynb
│
├── data/                  # Dados
│   ├── raw/              # Dados brutos do banco
│   └── processed/        # Dados processados
│
├── models/               # Modelos treinados
│
├── docs/                 # Documentação
│   ├── DATA_DICTIONARY.md    # Dicionário de dados
│   └── GETTING_STARTED.md    # Este arquivo
│
├── pyproject.toml        # Dependências Poetry
├── poetry.lock           # Lock file
├── Makefile              # Comandos úteis
└── README.md             # Documentação principal
```

## Próximas Atividades Sugeridas

### Fase 1: Exploração de Dados (1-2 dias)

1. Executar análise exploratória completa no Jupyter
2. Identificar padrões temporais
3. Detectar valores faltantes e outliers
4. Analisar correlações entre variáveis
5. Visualizar distribuições

### Fase 2: Preparação dos Dados (2-3 dias)

1. Limpeza de dados
2. Tratamento de valores nulos
3. Feature Engineering:
   - Variáveis temporais (hora, dia da semana)
   - Lag features
   - Médias móveis
   - Interações entre variáveis
4. Normalização/padronização
5. Split train/test/validation

### Fase 3: Modelagem (3-5 dias)

**Possíveis problemas a resolver**:

1. **Classificação de Qualidade da Água**
   - Target: Boa/Ruim baseado em limites do CONAMA
   - Algoritmos: Random Forest, XGBoost, LightGBM

2. **Regressão**
   - Predizer OD_SAT ou OD_MGL
   - Algoritmos: Linear Regression, Ridge, Lasso, Gradient Boosting

3. **Detecção de Anomalias**
   - Identificar leituras suspeitas
   - Algoritmos: Isolation Forest, Autoencoder, One-Class SVM

4. **Séries Temporais**
   - Previsão de tendências
   - Algoritmos: ARIMA, Prophet, LSTM

### Fase 4: Avaliação e Otimização (2-3 dias)

1. Cross-validation
2. Hyperparameter tuning
3. Feature importance analysis
4. Model interpretation (SHAP, LIME)
5. Comparação de modelos

### Fase 5: Deploy e Monitoramento

1. Serialização do modelo
2. API para predições
3. Dashboard de monitoramento
4. Documentação final

## Comandos Rápidos

```bash
# Ver todos os comandos disponíveis
make help

# Instalar/atualizar dependências
make install

# Testar conexão com banco
make test-db

# Abrir Jupyter
make notebook

# Formatar código
make format

# Verificar qualidade
make lint

# Limpar arquivos temporários
make clean
```

## Recursos Úteis

### Documentação
- [Poetry Documentation](https://python-poetry.org/docs/)
- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Scikit-learn Documentation](https://scikit-learn.org/stable/)
- [CONAMA 357/2005](https://www.icmbio.gov.br/cepsul/images/stories/legislacao/Resolucao/2005/res_conama_357_2005_classificacao_corpos_agua_rtfcda_altrd_res_393_2007_397_2008_410_2009_430_2011.pdf)

### Bibliotecas Principais Instaladas
- **pandas**: Manipulação de dados
- **numpy**: Computação numérica
- **matplotlib/seaborn**: Visualização
- **scikit-learn**: Machine Learning
- **xgboost/lightgbm**: Gradient Boosting
- **pytest**: Testes
- **black/flake8**: Qualidade de código

## Dicas de Boas Práticas

1. **Sempre trabalhe em uma branch separada** (se usar git)
2. **Commit frequentemente** com mensagens descritivas
3. **Documente suas descobertas** nos notebooks
4. **Mantenha o código limpo** usando black e flake8
5. **Escreva testes** para funções críticas
6. **Versione seus dados** e modelos
7. **Use logging** ao invés de print()
8. **Salve experimentos** com MLflow ou similar

## Suporte

Para dúvidas sobre:
- **Poetry**: Consulte a documentação oficial
- **Dados**: Veja [DATA_DICTIONARY.md](DATA_DICTIONARY.md)
- **Projeto**: Consulte o [README.md](../README.md)

---

**Última atualização**: 2025-10-24
**Versão do Projeto**: 0.1.0
