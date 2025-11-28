# 🏗️ Plano de Implementação - Integração Ranking de Saneamento

## 📋 Índice

1. [Visão Geral](#visão-geral)
2. [Técnicas de Machine Learning Explicadas](#técnicas-de-machine-learning-explicadas)
3. [Arquitetura da Solução](#arquitetura-da-solução)
4. [Roadmap de Implementação](#roadmap-de-implementação)
5. [Pipeline de Dados](#pipeline-de-dados)
6. [Análise de Correlação](#análise-de-correlação)
7. [Modelos de ML Aprimorados](#modelos-de-ml-aprimorados)
8. [Dashboards e Visualizações](#dashboards-e-visualizações)
9. [Código de Exemplo](#código-de-exemplo)
10. [Melhorias Esperadas](#melhorias-esperadas)

---

## 🎯 Visão Geral

### Objetivo
Integrar os dados do **Ranking de Saneamento Básico no Brasil** com os dados de sensores do AquaGuard para:

1. **Enriquecer modelos preditivos** com contexto de infraestrutura sanitária
2. **Criar análises comparativas** entre cidades
3. **Identificar correlações** entre qualidade da água e indicadores de saneamento
4. **Gerar insights acionáveis** para gestores públicos

### Dados Disponíveis

**Ranking de Saneamento (100 cidades × 5 anos):**
- 24 indicadores de saneamento (ITA, IUA, ITE, IUE, ITR, etc.)
- Dados históricos 2021-2025
- Rankings comparativos

**Sensores AquaGuard (dados em tempo real):**
- H2S (Sulfeto de Hidrogênio)
- OD (Oxigênio Dissolvido)
- pH, Turbidez, Temperatura
- Timestamp e localização

---

## 🧠 Técnicas de Machine Learning Explicadas

### 1. Regressão Linear e R² (Coeficiente de Determinação)

#### O que é?
A **Regressão Linear** é um modelo que encontra a melhor linha reta para prever uma variável contínua (ex: H2S) baseada em uma ou mais variáveis independentes (ex: ITA, IUE, pH).

#### Fórmula Matemática
```
y = β₀ + β₁x₁ + β₂x₂ + ... + βₙxₙ + ε

Onde:
- y = variável alvo (ex: H2S)
- β₀ = intercepto
- β₁, β₂, ..., βₙ = coeficientes (pesos) de cada feature
- x₁, x₂, ..., xₙ = features (ITA, pH, etc.)
- ε = erro residual
```

#### R² - Coeficiente de Determinação

**O que mede?**
O R² indica **quanto da variação da variável alvo é explicada pelo modelo**.

**Fórmula:**
```
R² = 1 - (SS_res / SS_tot)

Onde:
- SS_res = Σ(y_real - y_previsto)²  → Soma dos quadrados dos resíduos
- SS_tot = Σ(y_real - y_média)²     → Soma total dos quadrados
```

**Interpretação:**
- **R² = 1.0** (100%): Modelo perfeito, explica toda a variação
- **R² = 0.8** (80%): Modelo explica 80% da variação (muito bom)
- **R² = 0.5** (50%): Modelo explica metade da variação (razoável)
- **R² = 0.0** (0%): Modelo não explica nada (ruim)
- **R² < 0**: Modelo pior que usar apenas a média

**Exemplo Prático:**
```python
# Previsão de H2S baseado em ITA e pH
# Dados reais: H2S = [0.5, 1.2, 0.8, 1.5, 0.3]
# Previsões:   H2S = [0.6, 1.1, 0.9, 1.4, 0.4]
# R² = 0.92 → Modelo explica 92% da variação do H2S!
```

**Por que é importante no AquaGuard?**
- Quantifica o impacto de indicadores de saneamento (ITA, IUE) na qualidade da água
- Permite validar se infraestrutura sanitária realmente afeta leituras dos sensores
- Ajuda a priorizar investimentos (features com maior coeficiente β)

---

### 2. Random Forest (Floresta Aleatória)

#### O que é?
**Random Forest** é um método de **ensemble learning** que combina múltiplas árvores de decisão para fazer previsões mais robustas e precisas.

#### Como Funciona?

**1. Árvore de Decisão Individual:**
```
                      [pH < 7.0?]
                     /            \
                   Sim             Não
                   /                 \
            [ITA < 80?]         [H2S < 0.5?]
            /        \           /         \
          Sim        Não       Sim         Não
          /            \        /            \
     Risco Alto   Risco Médio  Seguro   Risco Médio
```

**2. Random Forest = N Árvores:**
```
Árvore 1 → Risco Alto
Árvore 2 → Risco Médio
Árvore 3 → Risco Alto      }  Votação/Média
Árvore 4 → Risco Alto      }
...                        }  → Resultado: Risco Alto (3/5 votos)
Árvore N → Risco Médio
```

#### Processo de Treinamento

**Bootstrap Aggregating (Bagging):**
```python
Para cada árvore i de 1 a N:
    1. Criar amostra aleatória dos dados (com reposição)
    2. Selecionar subset aleatório de features
    3. Treinar árvore de decisão nessa amostra
    4. Armazenar árvore treinada

Previsão:
    - Regressão: Média das previsões de todas as árvores
    - Classificação: Voto majoritário
```

#### Feature Importance (Importância de Features)

**O que é?**
Mede **quanto cada feature contribui para as previsões** do modelo.

**Como calcular:**
```
Importância(feature) = Média da redução de impureza ao usar essa feature em splits

Exemplo no AquaGuard:
- ITA (Tratamento de Água): 35%
- pH: 25%
- IUE (Esgoto): 20%
- Temperatura: 15%
- Outros: 5%
```

**Interpretação:**
- ITA tem **maior impacto** nas previsões de qualidade da água
- Investir em tratamento de água terá **maior retorno** que outros indicadores

#### Vantagens do Random Forest

✅ **Não linear**: Captura relações complexas (ex: pH entre 6.5-7.5 é bom, fora disso é ruim)
✅ **Robusto a outliers**: Árvores individuais lidam bem com valores extremos
✅ **Feature importance**: Identifica quais variáveis são mais importantes
✅ **Sem overfitting**: Média de N árvores reduz variância
✅ **Funciona com features categóricas**: Ex: "Cidade", "Região"

#### Desvantagens

❌ **Menos interpretável**: Difícil explicar por que previu X (vs. Regressão Linear)
❌ **Memória**: Armazena N árvores completas
❌ **Tempo de treinamento**: Mais lento que modelos lineares

---

### 3. Gradient Boosting (XGBoost, LightGBM)

#### O que é?
**Gradient Boosting** é outro método de ensemble que **treina árvores sequencialmente**, onde cada nova árvore tenta corrigir os erros da anterior.

#### Diferença: Random Forest vs Gradient Boosting

**Random Forest (Paralelo):**
```
Dados → Árvore 1 (independente)
     → Árvore 2 (independente)    } Média/Voto
     → Árvore 3 (independente)
```

**Gradient Boosting (Sequencial):**
```
Dados → Árvore 1 → Resíduos₁ → Árvore 2 → Resíduos₂ → Árvore 3 → ... → Previsão Final

Previsão = Árvore₁ + α×Árvore₂ + α×Árvore₃ + ...
(α = learning rate, ex: 0.1)
```

#### Como Funciona?

**Passo a Passo:**
```python
1. Inicializar: previsão = média(y)
2. Para cada árvore t de 1 a N:
   a. Calcular resíduos = y_real - previsão_atual
   b. Treinar árvore para prever os resíduos
   c. Atualizar: previsão += learning_rate × árvore(X)
3. Previsão final = soma de todas as árvores
```

**Exemplo Numérico:**
```
Dados: H2S_real = [1.0, 2.0, 3.0]

Árvore 1: prevê média = [2.0, 2.0, 2.0]
Resíduos₁ = [-1.0, 0.0, 1.0]

Árvore 2: aprende a prever resíduos = [-0.8, 0.1, 0.9]
Previsão₂ = [2.0, 2.0, 2.0] + 0.1×[-0.8, 0.1, 0.9] = [1.92, 2.01, 2.09]

Árvore 3: aprende novos resíduos...
```

#### XGBoost vs LightGBM

**XGBoost (Extreme Gradient Boosting):**
- ✅ Mais robusto
- ✅ Melhor performance em datasets pequenos/médios
- ❌ Mais lento

**LightGBM (Light Gradient Boosting Machine):**
- ✅ Muito mais rápido (10-20x)
- ✅ Melhor em datasets grandes (>10k samples)
- ✅ Menor uso de memória
- ❌ Pode overfitar em datasets pequenos

**Quando usar no AquaGuard?**
- **XGBoost**: Dados de sensores (milhares de leituras)
- **LightGBM**: Se tivermos +100k leituras de sensores

---

### 4. Métricas de Avaliação

#### Para Regressão (prever valores contínuos)

**1. R² (Coeficiente de Determinação)**
```
R² = 1 - (SS_res / SS_tot)
Interpretação: % de variação explicada (0-100%)
Bom: R² > 0.7
```

**2. MSE (Mean Squared Error)**
```
MSE = (1/n) × Σ(y_real - y_previsto)²
Interpretação: Penaliza erros grandes
Unidade: quadrado da variável (ex: ppm²)
Bom: MSE próximo de 0
```

**3. RMSE (Root Mean Squared Error)**
```
RMSE = √MSE
Interpretação: Erro médio na mesma unidade da variável
Unidade: mesma da variável (ex: ppm)
Bom: RMSE < 10% do range dos dados
```

**4. MAE (Mean Absolute Error)**
```
MAE = (1/n) × Σ|y_real - y_previsto|
Interpretação: Erro médio absoluto
Menos sensível a outliers que MSE
Bom: MAE < 5% do range dos dados
```

**Exemplo Prático - Previsão de H2S:**
```python
# Dados
y_real     = [0.5, 1.2, 0.8, 1.5, 0.3]
y_previsto = [0.6, 1.1, 0.9, 1.4, 0.4]

# Cálculos
R²   = 0.92  → Explica 92% da variação (excelente!)
MSE  = 0.014 → Erro quadrático médio
RMSE = 0.12  → Erro de ~0.12 ppm em média
MAE  = 0.10  → Erro absoluto de 0.1 ppm
```

#### Para Classificação (prever categorias)

**1. Accuracy (Acurácia)**
```
Accuracy = (VP + VN) / Total
VP = Verdadeiros Positivos
VN = Verdadeiros Negativos
Interpretação: % de acertos
Bom: > 80%
```

**2. Precision (Precisão)**
```
Precision = VP / (VP + FP)
Interpretação: Das previsões positivas, quantas estão corretas?
Importante quando: Falso Positivo é caro
```

**3. Recall (Revocação)**
```
Recall = VP / (VP + FN)
Interpretação: Dos casos positivos reais, quantos foram detectados?
Importante quando: Falso Negativo é perigoso
```

**4. F1-Score**
```
F1 = 2 × (Precision × Recall) / (Precision + Recall)
Interpretação: Média harmônica de Precision e Recall
Balanceado: Considera tanto FP quanto FN
```

**Exemplo - Classificação de Risco de Contaminação:**
```
Confusion Matrix:
                Previsto
                Seguro  Risco
Real  Seguro      85      5      → 85 VP, 5 FN
      Risco       10     100     → 100 VP, 10 FP

Accuracy  = (85 + 100) / 200 = 92.5%
Precision = 100 / (100 + 10) = 90.9%  (poucos falsos alarmes)
Recall    = 100 / (100 + 5)  = 95.2%  (detecta quase todos os riscos)
F1-Score  = 2 × (0.909 × 0.952) / (0.909 + 0.952) = 93.0%
```

**Quando usar cada métrica?**
- **Accuracy**: Dataset balanceado, erros têm custo similar
- **Precision**: Evitar falsos alarmes (ex: notificações de risco)
- **Recall**: Detectar todos os casos de risco (ex: contaminação grave)
- **F1-Score**: Balancear Precision e Recall

---

### 5. Correlação (Pearson vs Spearman)

#### Correlação de Pearson

**O que mede?**
Relação **linear** entre duas variáveis.

**Fórmula:**
```
r = Σ[(x - x̄)(y - ȳ)] / √[Σ(x - x̄)² × Σ(y - ȳ)²]

Interpretação:
r = +1.0 → Correlação positiva perfeita (x ↑ → y ↑)
r = +0.7 → Correlação positiva forte
r = +0.3 → Correlação positiva fraca
r =  0.0 → Sem correlação
r = -0.3 → Correlação negativa fraca
r = -0.7 → Correlação negativa forte
r = -1.0 → Correlação negativa perfeita (x ↑ → y ↓)
```

**Exemplo no AquaGuard:**
```python
ITA (Tratamento de Água) vs OD (Oxigênio Dissolvido)
r = +0.85 → Forte correlação positiva
Interpretação: Cidades com melhor tratamento têm maior OD
```

#### Correlação de Spearman

**O que mede?**
Relação **monotônica** (crescente ou decrescente), não necessariamente linear.

**Quando usar?**
- Relações não lineares
- Dados com outliers
- Variáveis ordinais (rankings)

**Exemplo:**
```
ITA vs H2S pode ter relação não linear:
- ITA baixo (0-50): H2S alto (relação forte)
- ITA médio (50-80): H2S moderado (relação moderada)
- ITA alto (80-100): H2S baixo (relação fraca)

Pearson: r = -0.65
Spearman: ρ = -0.82 (captura melhor a relação)
```

---

## 🏛️ Arquitetura da Solução

### Visão Geral do Sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                    CAMADA DE DADOS (DATA LAYER)                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐           ┌──────────────────┐           │
│  │  PDF Ranking     │           │  Sensores MySQL  │           │
│  │  Saneamento      │  Extract  │  (tempo real)    │           │
│  │  (2021-2025)     │  ──────>  │  H2S, OD, pH     │           │
│  └──────────────────┘           └──────────────────┘           │
│         │                                │                      │
│         │ PyMuPDF                        │ SQLAlchemy           │
│         ▼                                ▼                      │
│  ┌──────────────────────────────────────────────────────┐      │
│  │         Tabela: ranking_saneamento                   │      │
│  │  Campos: cidade, ano, ITA, IUA, ITE, IUE, ITR, ...  │      │
│  └──────────────────────────────────────────────────────┘      │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│               CAMADA DE PROCESSAMENTO (PROCESSING)               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────────────────────────────────────┐         │
│  │  Feature Engineering & Merge                       │         │
│  │  • Join sensores + ranking por (cidade, ano)      │         │
│  │  • Criar features derivadas:                      │         │
│  │    - Δ_ITA = ITA_ano_atual - ITA_ano_anterior     │         │
│  │    - Score_saneamento_médio                       │         │
│  │    - Ranking_categoria (top/médio/baixo)          │         │
│  └────────────────────────────────────────────────────┘         │
│                              │                                   │
│                              ▼                                   │
│  ┌────────────────────────────────────────────────────┐         │
│  │  Análise Exploratória (EDA)                        │         │
│  │  • Correlação Pearson/Spearman                     │         │
│  │  • Scatter plots (ITA vs H2S)                      │         │
│  │  • Heatmaps de correlação                          │         │
│  │  • Análise temporal (2021-2025)                    │         │
│  └────────────────────────────────────────────────────┘         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              CAMADA DE MACHINE LEARNING (ML LAYER)               │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌───────────────┐ │
│  │ Linear Regression│  │  Random Forest   │  │   XGBoost     │ │
│  │                  │  │                  │  │               │ │
│  │ Features:        │  │ Features:        │  │ Features:     │ │
│  │ • ITA, IUE, ITR  │  │ • Todos os 24    │  │ • Feature     │ │
│  │ • pH, Temp, OD   │  │   indicadores    │  │   selection   │ │
│  │                  │  │ • Features       │  │   automática  │ │
│  │ Target: H2S      │  │   derivadas      │  │               │ │
│  │                  │  │                  │  │ Target: Risco │ │
│  │ Métrica: R²      │  │ Target: H2S, OD  │  │               │ │
│  └──────────────────┘  └──────────────────┘  └───────────────┘ │
│                                                                  │
│  ┌────────────────────────────────────────────────────┐         │
│  │  Model Evaluation & Selection                      │         │
│  │  • Cross-validation (K-Fold, 5 folds)              │         │
│  │  • Comparação R², MSE, MAE                         │         │
│  │  • Feature importance ranking                      │         │
│  │  • Hyperparameter tuning (GridSearch)              │         │
│  └────────────────────────────────────────────────────┘         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              CAMADA DE APLICAÇÃO (APPLICATION LAYER)             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────────────────────────────────────┐         │
│  │  📊 Dashboard: Ranking de Saneamento               │         │
│  │  • Mapa do Brasil com ITA por cidade               │         │
│  │  • Evolução temporal (2021-2025)                   │         │
│  │  • Top 10 / Bottom 10 cidades                      │         │
│  │  • Comparação cidade vs média nacional             │         │
│  └────────────────────────────────────────────────────┘         │
│                                                                  │
│  ┌────────────────────────────────────────────────────┐         │
│  │  🔬 Dashboard: Correlação Saneamento × Sensores    │         │
│  │  • Scatter: ITA vs H2S                             │         │
│  │  • Heatmap: 24 indicadores vs 5 sensores          │         │
│  │  • Análise de impacto: "Δ ITA → Δ H2S"            │         │
│  └────────────────────────────────────────────────────┘         │
│                                                                  │
│  ┌────────────────────────────────────────────────────┐         │
│  │  🤖 ML Analysis: Modelos Aprimorados               │         │
│  │  • Previsão H2S com features de saneamento         │         │
│  │  • Comparação: Antes vs Depois (R² improvement)    │         │
│  │  • Feature importance com saneamento               │         │
│  └────────────────────────────────────────────────────┘         │
│                                                                  │
│  ┌────────────────────────────────────────────────────┐         │
│  │  💬 LLM Agent: Contexto Enriquecido                │         │
│  │  • RAG: PDFs de ranking + relatórios               │         │
│  │  • Queries: "Compare SP vs RJ em saneamento"       │         │
│  │  • Insights: "Cidades com ITA<50 têm 3x mais H2S" │         │
│  └────────────────────────────────────────────────────┘         │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🗺️ Roadmap de Implementação

### Fase 1: Extração e Estruturação de Dados (1-2 dias)

#### 1.1 Extração de PDFs
**Objetivo:** Extrair tabelas dos PDFs de ranking de saneamento.

**Ferramentas:**
- `PyMuPDF` (fitz) - Já instalado
- `pandas` - Já instalado
- Regex para parsing de tabelas

**Entregáveis:**
- `src/sanitation_extractor.py` - Módulo de extração
- `data/ranking_saneamento/processed/ranking_complete.csv` - Dados estruturados

**Critérios de Sucesso:**
- ✅ 100 cidades × 5 anos × 24 indicadores extraídos
- ✅ Validação: sem valores faltantes críticos (ITA, IUE, ITR)
- ✅ Formato: CSV com colunas `[cidade, ano, ITA, IUA, ITE, ...]`

---

#### 1.2 Criação de Tabela no MySQL
**Objetivo:** Armazenar dados de ranking no banco de dados.

**Schema SQL:**
```sql
CREATE TABLE ranking_saneamento (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cidade VARCHAR(100) NOT NULL,
    ano INT NOT NULL,
    ranking_geral INT,

    -- Indicadores de Água (10)
    ITA DECIMAL(5,2),  -- Índice Tratamento Água
    IUA DECIMAL(5,2),  -- Índice Uso Água
    IPA DECIMAL(5,2),  -- Índice Perdas Água
    IPD DECIMAL(5,2),  -- Índice Perdas Distribuição
    IPL DECIMAL(5,2),  -- Índice Perdas Lineares
    ICA DECIMAL(5,2),  -- Índice Cobertura Água
    IQA DECIMAL(5,2),  -- Índice Qualidade Água
    IAT DECIMAL(5,2),  -- Índice Atendimento Total
    IHI DECIMAL(5,2),  -- Índice Hidrometração
    ITH DECIMAL(5,2),  -- Índice Tratamento Hidrometrado

    -- Indicadores de Esgoto (10)
    ITE DECIMAL(5,2),  -- Índice Tratamento Esgoto
    IUE DECIMAL(5,2),  -- Índice Uso Esgoto
    ICE DECIMAL(5,2),  -- Índice Coleta Esgoto
    ITR DECIMAL(5,2),  -- Índice Tratamento Reuso
    IET DECIMAL(5,2),  -- Índice Eficiência Tratamento
    ICO DECIMAL(5,2),  -- Índice Cobertura Esgoto
    IAE DECIMAL(5,2),  -- Índice Atendimento Esgoto
    ILI DECIMAL(5,2),  -- Índice Ligações Irregulares
    IPE DECIMAL(5,2),  -- Índice Perdas Esgoto
    IEF DECIMAL(5,2),  -- Índice Efluentes

    -- Indicadores Gerais (4)
    IITH DECIMAL(5,2), -- Índice Investimento Total Habitante
    IIPH DECIMAL(5,2), -- Índice Investimento per Capita
    IPF DECIMAL(5,2),  -- Índice Perdas Faturamento
    ISA DECIMAL(5,2),  -- Índice Satisfação Atendimento

    -- Metadados
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

    -- Índices para performance
    INDEX idx_cidade (cidade),
    INDEX idx_ano (ano),
    INDEX idx_cidade_ano (cidade, ano),
    UNIQUE KEY unique_cidade_ano (cidade, ano)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

**Entregáveis:**
- Script SQL: `database/migrations/create_ranking_saneamento.sql`
- Função Python: `load_sanitation_data_to_mysql()` em `src/database_llm.py`

---

#### 1.3 Join com Dados de Sensores
**Objetivo:** Criar dataset unificado (sensores + saneamento).

**Lógica de Join:**
```python
# Assumindo que sensores têm campo 'cidade' e 'timestamp'
# Extrair ano do timestamp e fazer join

SELECT
    s.id,
    s.timestamp,
    s.cidade,
    YEAR(s.timestamp) as ano,
    s.h2s,
    s.od,
    s.ph,
    s.temperatura,
    s.turbidez,
    r.ITA,
    r.IUE,
    r.ITE,
    r.ITR,
    r.ranking_geral
FROM sensores_leituras s
LEFT JOIN ranking_saneamento r
    ON s.cidade = r.cidade
    AND YEAR(s.timestamp) = r.ano
WHERE s.timestamp >= '2021-01-01'
```

**Entregáveis:**
- Função: `load_merged_data()` em `src/utils.py`
- Validação: % de matches (esperado: >80%)

---

### Fase 2: Análise Exploratória de Dados (1 dia)

#### 2.1 Estatísticas Descritivas
**Objetivo:** Entender distribuições e outliers.

**Análises:**
```python
# 1. Estatísticas básicas
df[['ITA', 'IUE', 'ITE', 'h2s', 'od']].describe()

# 2. Distribuição de indicadores
# Quantas cidades têm ITA > 90? (Excelente)
# Quantas cidades têm ITA < 50? (Ruim)

# 3. Evolução temporal
# ITA médio por ano (2021 → 2025)
```

**Entregáveis:**
- Notebook: `notebooks/01_exploratory_analysis.ipynb`
- Relatório: Sumário estatístico em markdown

---

#### 2.2 Matriz de Correlação
**Objetivo:** Identificar quais indicadores de saneamento correlacionam com sensores.

**Método:**
```python
import pandas as pd
import seaborn as sns

# Features de saneamento
sanitation_features = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR', 'IITH', 'IIPH', ...]

# Features de sensores
sensor_features = ['h2s', 'od', 'ph', 'temperatura', 'turbidez']

# Calcular correlações
correlation_matrix = df[sanitation_features + sensor_features].corr()

# Focar em correlações cruzadas
cross_corr = correlation_matrix.loc[sanitation_features, sensor_features]

# Visualizar
sns.heatmap(cross_corr, annot=True, cmap='RdYlGn', center=0)
```

**Hipóteses a Testar:**
- H1: ITA ↑ → H2S ↓ (melhor tratamento = menos sulfeto)
- H2: ITE ↑ → OD ↑ (melhor esgoto = mais oxigênio)
- H3: ITR ↑ → pH mais estável (tratamento reduz variação)

**Entregáveis:**
- Heatmap de correlação
- Lista de top 10 correlações mais fortes
- Relatório de validação/rejeição de hipóteses

---

#### 2.3 Scatter Plots e Visualizações
**Objetivo:** Visualizar relações bivariadas.

**Plots Principais:**
```python
# 1. ITA vs H2S (esperado: correlação negativa)
plt.scatter(df['ITA'], df['h2s'], alpha=0.5)
plt.xlabel('ITA - Índice Tratamento Água')
plt.ylabel('H2S (ppm)')

# 2. Evolução temporal
df.groupby('ano')[['ITA', 'h2s']].mean().plot()

# 3. Comparação por faixa de ITA
df['ITA_categoria'] = pd.cut(df['ITA'], bins=[0, 50, 80, 100], labels=['Ruim', 'Regular', 'Bom'])
df.boxplot(column='h2s', by='ITA_categoria')
```

**Entregáveis:**
- 10+ visualizações salvas em `reports/figures/`
- Insights documentados

---

### Fase 3: Feature Engineering (1 dia)

#### 3.1 Features Derivadas
**Objetivo:** Criar novas variáveis que capturam informação útil.

**Features Propostas:**

**1. Deltas Temporais (Variação Ano a Ano):**
```python
df['delta_ITA'] = df.groupby('cidade')['ITA'].diff()
df['delta_h2s'] = df.groupby('cidade')['h2s'].diff()

# Interpretação:
# Se delta_ITA > 0 e delta_h2s < 0 → Investimento em tratamento reduziu H2S
```

**2. Scores Agregados:**
```python
# Score geral de saneamento (média ponderada)
df['score_saneamento'] = (
    0.3 * df['ITA'] +  # Tratamento água (peso 30%)
    0.3 * df['ITE'] +  # Tratamento esgoto (peso 30%)
    0.2 * df['IUE'] +  # Uso esgoto (peso 20%)
    0.2 * df['ITR']    # Tratamento reuso (peso 20%)
) / 100
```

**3. Categorias:**
```python
# Categorizar ranking
df['ranking_categoria'] = pd.cut(
    df['ranking_geral'],
    bins=[0, 30, 70, 100],
    labels=['Top', 'Médio', 'Baixo']
)

# Categorizar ITA
df['ITA_nivel'] = pd.cut(
    df['ITA'],
    bins=[0, 50, 80, 100],
    labels=['Crítico', 'Regular', 'Bom']
)
```

**4. Interações:**
```python
# Produto de indicadores relacionados
df['ITA_x_ITE'] = df['ITA'] * df['ITE']  # Qualidade geral (água + esgoto)

# Razões
df['ratio_agua_esgoto'] = df['ITA'] / (df['ITE'] + 1)  # Desbalanceamento
```

**5. Lags (histórico):**
```python
# ITA do ano anterior
df['ITA_lag1'] = df.groupby('cidade')['ITA'].shift(1)

# Média móvel 3 anos
df['ITA_ma3'] = df.groupby('cidade')['ITA'].rolling(3).mean().reset_index(0, drop=True)
```

**Entregáveis:**
- Função: `create_sanitation_features()` em `src/utils.py`
- +20 features derivadas documentadas

---

#### 3.2 Feature Selection
**Objetivo:** Selecionar features mais relevantes para evitar overfitting.

**Métodos:**

**1. Correlation-based:**
```python
# Remover features com correlação < 0.1 com target
correlations = df.corr()['h2s'].abs().sort_values(ascending=False)
selected_features = correlations[correlations > 0.1].index.tolist()
```

**2. Random Forest Feature Importance:**
```python
from sklearn.ensemble import RandomForestRegressor

rf = RandomForestRegressor(n_estimators=100, random_state=42)
rf.fit(X_train, y_train)

# Ranking de importância
importances = pd.DataFrame({
    'feature': X_train.columns,
    'importance': rf.feature_importances_
}).sort_values('importance', ascending=False)

# Manter top 15 features
top_features = importances.head(15)['feature'].tolist()
```

**3. Recursive Feature Elimination (RFE):**
```python
from sklearn.feature_selection import RFE

rfe = RFE(estimator=LinearRegression(), n_features_to_select=10)
rfe.fit(X_train, y_train)
selected_features = X_train.columns[rfe.support_]
```

**Entregáveis:**
- Lista final de features selecionadas
- Comparação de performance (All features vs Selected)

---

### Fase 4: Modelos de Machine Learning (2-3 dias)

#### 4.1 Baseline: Modelos Atuais (Sem Saneamento)
**Objetivo:** Estabelecer benchmark para comparação.

**Modelos a Treinar:**
```python
# Apenas features de sensores
features_baseline = ['ph', 'temperatura', 'od', 'turbidez']
target = 'h2s'

models_baseline = {
    'Linear Regression': LinearRegression(),
    'Random Forest': RandomForestRegressor(n_estimators=100),
    'XGBoost': XGBRegressor(n_estimators=100)
}

# Treinar e avaliar
for name, model in models_baseline.items():
    model.fit(X_train_baseline, y_train)
    y_pred = model.predict(X_test_baseline)

    r2 = r2_score(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)

    print(f"{name} - R²: {r2:.3f}, MSE: {mse:.3f}, MAE: {mae:.3f}")
```

**Resultados Esperados (Baseline):**
```
Linear Regression - R²: 0.65, MSE: 0.25, MAE: 0.18
Random Forest     - R²: 0.72, MSE: 0.20, MAE: 0.15
XGBoost           - R²: 0.74, MSE: 0.19, MAE: 0.14
```

---

#### 4.2 Modelos Aprimorados (Com Saneamento)
**Objetivo:** Melhorar performance adicionando features de saneamento.

**Features Completas:**
```python
features_enhanced = [
    # Sensores (baseline)
    'ph', 'temperatura', 'od', 'turbidez',

    # Saneamento (novos)
    'ITA', 'ITE', 'IUE', 'ITR',

    # Derivados (feature engineering)
    'score_saneamento', 'delta_ITA', 'ITA_x_ITE',
    'ranking_categoria_encoded'
]

target = 'h2s'
```

**Treinamento:**
```python
models_enhanced = {
    'Linear Regression': LinearRegression(),
    'Random Forest': RandomForestRegressor(
        n_estimators=200,
        max_depth=15,
        min_samples_split=5,
        random_state=42
    ),
    'XGBoost': XGBRegressor(
        n_estimators=200,
        max_depth=10,
        learning_rate=0.1,
        subsample=0.8,
        random_state=42
    )
}

# Treinar e avaliar
results = {}
for name, model in models_enhanced.items():
    model.fit(X_train_enhanced, y_train)
    y_pred = model.predict(X_test_enhanced)

    results[name] = {
        'R²': r2_score(y_test, y_pred),
        'MSE': mean_squared_error(y_test, y_pred),
        'MAE': mean_absolute_error(y_test, y_pred),
        'RMSE': np.sqrt(mean_squared_error(y_test, y_pred))
    }
```

**Resultados Esperados (Com Saneamento):**
```
Linear Regression - R²: 0.78 (+0.13), MSE: 0.16, MAE: 0.13
Random Forest     - R²: 0.85 (+0.13), MSE: 0.11, MAE: 0.09
XGBoost           - R²: 0.87 (+0.13), MSE: 0.10, MAE: 0.08
```

**Melhoria Esperada:** +10-15% no R²

---

#### 4.3 Cross-Validation
**Objetivo:** Garantir que modelos generalizam bem.

**K-Fold Cross-Validation:**
```python
from sklearn.model_selection import cross_val_score, KFold

kfold = KFold(n_splits=5, shuffle=True, random_state=42)

for name, model in models_enhanced.items():
    # Calcular R² em 5 folds
    cv_scores = cross_val_score(
        model, X_train_enhanced, y_train,
        cv=kfold,
        scoring='r2'
    )

    print(f"{name}")
    print(f"  R² médio: {cv_scores.mean():.3f} ± {cv_scores.std():.3f}")
    print(f"  R² min: {cv_scores.min():.3f}")
    print(f"  R² max: {cv_scores.max():.3f}")
```

**Interpretação:**
- Se `std < 0.05`: Modelo estável (bom)
- Se `min` muito menor que `mean`: Pode ter overfitting em alguns folds

---

#### 4.4 Hyperparameter Tuning
**Objetivo:** Otimizar parâmetros dos modelos.

**Random Forest - GridSearchCV:**
```python
from sklearn.model_selection import GridSearchCV

param_grid = {
    'n_estimators': [100, 200, 300],
    'max_depth': [10, 15, 20, None],
    'min_samples_split': [2, 5, 10],
    'min_samples_leaf': [1, 2, 4]
}

grid_search = GridSearchCV(
    RandomForestRegressor(random_state=42),
    param_grid,
    cv=5,
    scoring='r2',
    n_jobs=-1,
    verbose=2
)

grid_search.fit(X_train_enhanced, y_train)

print("Melhores parâmetros:", grid_search.best_params_)
print("Melhor R²:", grid_search.best_score_)

# Treinar modelo final com melhores parâmetros
best_rf = grid_search.best_estimator_
```

**XGBoost - RandomizedSearchCV (mais rápido):**
```python
from sklearn.model_selection import RandomizedSearchCV
from scipy.stats import randint, uniform

param_dist = {
    'n_estimators': randint(100, 500),
    'max_depth': randint(5, 20),
    'learning_rate': uniform(0.01, 0.3),
    'subsample': uniform(0.6, 0.4),
    'colsample_bytree': uniform(0.6, 0.4)
}

random_search = RandomizedSearchCV(
    XGBRegressor(random_state=42),
    param_dist,
    n_iter=50,  # 50 combinações aleatórias
    cv=5,
    scoring='r2',
    n_jobs=-1,
    random_state=42
)

random_search.fit(X_train_enhanced, y_train)
best_xgb = random_search.best_estimator_
```

---

#### 4.5 Feature Importance Analysis
**Objetivo:** Identificar quais features mais contribuem.

**Random Forest Importances:**
```python
importances = pd.DataFrame({
    'feature': X_train_enhanced.columns,
    'importance': best_rf.feature_importances_
}).sort_values('importance', ascending=False)

print(importances.head(10))

# Visualizar
import matplotlib.pyplot as plt
importances.head(15).plot(
    x='feature',
    y='importance',
    kind='barh',
    figsize=(10, 6)
)
plt.title('Top 15 Features - Random Forest')
plt.xlabel('Importância')
```

**Resultado Esperado:**
```
      feature             importance
0     ITA                 0.28  ← Mais importante!
1     od                  0.22
2     ITE                 0.15
3     ph                  0.12
4     score_saneamento    0.10
5     temperatura         0.08
...
```

**Insights:**
- ITA (Tratamento de Água) é a feature mais importante
- Investir em tratamento tem maior impacto na qualidade da água
- Features de saneamento representam ~50% da importância total

---

#### 4.6 Modelos de Classificação (Risco)
**Objetivo:** Classificar nível de risco de contaminação.

**Criar Target Categórico:**
```python
# Definir limites de risco baseado em H2S
df['risco'] = pd.cut(
    df['h2s'],
    bins=[-np.inf, 0.3, 0.7, np.inf],
    labels=['Seguro', 'Moderado', 'Alto']
)
```

**Treinar Classificadores:**
```python
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix

# Modelo
rf_clf = RandomForestClassifier(
    n_estimators=200,
    max_depth=15,
    random_state=42
)

rf_clf.fit(X_train_enhanced, y_train_risk)
y_pred_risk = rf_clf.predict(X_test_enhanced)

# Avaliar
print(classification_report(y_test_risk, y_pred_risk))
print(confusion_matrix(y_test_risk, y_pred_risk))
```

**Métricas Esperadas:**
```
              precision    recall  f1-score   support
     Seguro       0.92      0.95      0.93       120
   Moderado       0.78      0.74      0.76        50
       Alto       0.88      0.85      0.86        30

   accuracy                           0.88       200
```

---

### Fase 5: Dashboards e Visualizações (2 dias)

#### 5.1 Dashboard: Ranking de Saneamento
**Objetivo:** Visualizar indicadores de saneamento por cidade.

**Componentes:**

**1. Mapa do Brasil:**
```python
import plotly.express as px

fig = px.scatter_geo(
    df,
    lat='latitude',
    lon='longitude',
    color='ITA',
    size='ranking_geral',
    hover_name='cidade',
    hover_data=['ITA', 'ITE', 'IUE'],
    color_continuous_scale='RdYlGn',
    scope='south america'
)
```

**2. Top 10 / Bottom 10:**
```python
top10 = df.nlargest(10, 'ITA')[['cidade', 'ITA', 'ranking_geral']]
bottom10 = df.nsmallest(10, 'ITA')[['cidade', 'ITA', 'ranking_geral']]

fig = px.bar(
    top10,
    x='cidade',
    y='ITA',
    title='Top 10 Cidades - Tratamento de Água'
)
```

**3. Evolução Temporal:**
```python
fig = px.line(
    df.groupby('ano')['ITA'].mean().reset_index(),
    x='ano',
    y='ITA',
    title='Evolução do ITA Médio Nacional (2021-2025)'
)
```

**Entregáveis:**
- `pages/sanitation_ranking_page.py` - Nova página Streamlit
- Integração em `app.py` sidebar

---

#### 5.2 Dashboard: Correlação Saneamento × Sensores
**Objetivo:** Mostrar impacto de saneamento na qualidade da água.

**Componentes:**

**1. Heatmap de Correlação:**
```python
import seaborn as sns

corr_matrix = df[[
    'ITA', 'ITE', 'IUE', 'ITR',
    'h2s', 'od', 'ph', 'temperatura', 'turbidez'
]].corr()

fig, ax = plt.subplots(figsize=(10, 8))
sns.heatmap(corr_matrix, annot=True, cmap='RdYlGn', center=0, ax=ax)
st.pyplot(fig)
```

**2. Scatter: ITA vs H2S:**
```python
fig = px.scatter(
    df,
    x='ITA',
    y='h2s',
    color='ano',
    size='ranking_geral',
    trendline='ols',  # Linha de tendência
    title='Impacto do Tratamento de Água no H2S'
)

# Adicionar anotações
fig.add_annotation(
    text=f"Correlação: {df['ITA'].corr(df['h2s']):.2f}",
    xref="paper", yref="paper",
    x=0.05, y=0.95
)
```

**3. Análise de Impacto:**
```python
# Comparar H2S médio por faixa de ITA
df['ITA_faixa'] = pd.cut(df['ITA'], bins=[0, 50, 80, 100], labels=['<50', '50-80', '>80'])

impact_analysis = df.groupby('ITA_faixa')['h2s'].agg(['mean', 'std', 'count'])

fig = px.bar(
    impact_analysis.reset_index(),
    x='ITA_faixa',
    y='mean',
    error_y='std',
    title='H2S Médio por Faixa de ITA'
)
```

**Insights a Destacar:**
- "Cidades com ITA > 80 têm H2S 60% menor"
- "Cada +10 pontos em ITA reduz H2S em 0.05 ppm"

**Entregáveis:**
- `pages/correlation_analysis_page.py` - Nova página Streamlit

---

#### 5.3 Dashboard: ML Analysis Aprimorado
**Objetivo:** Mostrar melhorias nos modelos com saneamento.

**Componentes:**

**1. Comparação Antes vs Depois:**
```python
comparison = pd.DataFrame({
    'Modelo': ['Linear Reg', 'Random Forest', 'XGBoost'],
    'R² (Sem Saneamento)': [0.65, 0.72, 0.74],
    'R² (Com Saneamento)': [0.78, 0.85, 0.87],
    'Melhoria (%)': [20, 18, 18]
})

fig = px.bar(
    comparison,
    x='Modelo',
    y=['R² (Sem Saneamento)', 'R² (Com Saneamento)'],
    barmode='group',
    title='Impacto do Saneamento na Performance dos Modelos'
)
```

**2. Feature Importance:**
```python
# Top 15 features mais importantes
top_features = feature_importances.head(15)

fig = px.bar(
    top_features,
    x='importance',
    y='feature',
    orientation='h',
    title='Features Mais Importantes - Random Forest'
)

# Destacar features de saneamento em cor diferente
colors = ['blue' if 'I' in f else 'gray' for f in top_features['feature']]
fig.update_traces(marker_color=colors)
```

**3. Previsões vs Real:**
```python
# Scatter plot: y_real vs y_pred
fig = px.scatter(
    x=y_test,
    y=y_pred,
    labels={'x': 'H2S Real', 'y': 'H2S Previsto'},
    title=f'Previsões vs Real (R² = {r2:.2f})'
)

# Linha de previsão perfeita (y=x)
fig.add_shape(
    type='line',
    x0=y_test.min(), y0=y_test.min(),
    x1=y_test.max(), y1=y_test.max(),
    line=dict(color='red', dash='dash')
)
```

**Entregáveis:**
- Atualizar `pages/ml_analysis_page.py` com nova seção "Impacto de Saneamento"

---

### Fase 6: Enriquecimento do LLM Agent (1 dia)

#### 6.1 Adicionar PDFs de Ranking ao RAG
**Objetivo:** LLM pode responder perguntas sobre saneamento.

**Implementação:**
```python
# Em src/llm_agent.py
def load_sanitation_documents():
    """Carrega PDFs de ranking de saneamento."""
    pdf_paths = list(Path("data/ranking_saneamento").glob("*.pdf"))

    # Usar cache existente
    cache = get_embedding_cache()
    cache_exists, doc_hash = cache.faiss_index_exists(pdf_paths)

    embeddings = get_embeddings_model()

    if cache_exists:
        vectorstore = cache.load_faiss_index(embeddings, doc_hash)
        if vectorstore:
            return vectorstore.as_retriever(search_kwargs={"k": 5})

    # Processar PDFs
    loader = PyMuPDFLoader(pdf_paths)
    docs = loader.load()

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    splits = text_splitter.split_documents(docs)

    # Criar vectorstore e cachear
    vectorstore = FAISS.from_documents(splits, embeddings)
    cache.save_faiss_index(vectorstore, doc_hash, pdf_paths)

    return vectorstore.as_retriever(search_kwargs={"k": 5})
```

**Queries de Exemplo:**
```
Usuário: "Qual cidade tem melhor saneamento no Brasil?"
LLM: "De acordo com o ranking, Franca-SP lidera com ITA de 98.5..."

Usuário: "Compare São Paulo e Rio de Janeiro em tratamento de esgoto"
LLM: "São Paulo: ITE = 85.2, Rio de Janeiro: ITE = 72.1..."

Usuário: "Cidades com ITA < 50 têm mais H2S?"
LLM: "Sim, a análise mostra que cidades com ITA < 50 apresentam H2S 3x maior..."
```

**Entregáveis:**
- Integrar em `pages/llm_agent_page.py`
- Adicionar selector: "Base de Conhecimento: [Sensores] [Saneamento] [Ambos]"

---

#### 6.2 Criar Prompts Especializados
**Objetivo:** LLM fornece insights específicos de saneamento.

**Prompt Template:**
```python
sanitation_prompt = """
Você é um especialista em saneamento básico e qualidade da água.

Contexto disponível:
- Ranking de saneamento de 100 cidades brasileiras (2021-2025)
- Dados de sensores de qualidade da água (H2S, OD, pH)
- 24 indicadores de saneamento (ITA, ITE, IUE, etc.)

Sua tarefa:
1. Analisar correlações entre saneamento e qualidade da água
2. Identificar cidades com maiores problemas
3. Sugerir prioridades de investimento
4. Explicar impacto de indicadores na saúde pública

Use dados concretos e cite rankings quando possível.

Pergunta do usuário: {question}

Documentos relevantes:
{context}

Resposta:
"""
```

**Entregáveis:**
- Arquivo: `src/prompts/sanitation_analyst.py`
- Integrar em `setup_rag_chain()`

---

### Fase 7: Testes e Validação (1 dia)

#### 7.1 Testes Unitários
**Objetivo:** Garantir qualidade do código.

**Casos de Teste:**
```python
# tests/test_sanitation_extractor.py
def test_extract_pdf_table():
    """Testa extração de tabelas do PDF."""
    result = extract_sanitation_data("data/ranking_saneamento/ranking_2025.pdf")

    assert len(result) == 100  # 100 cidades
    assert 'ITA' in result.columns
    assert result['ITA'].notnull().all()  # Sem valores faltantes

def test_feature_engineering():
    """Testa criação de features derivadas."""
    df = pd.DataFrame({
        'ITA': [50, 80, 90],
        'ITE': [60, 70, 95]
    })

    df_enhanced = create_sanitation_features(df)

    assert 'score_saneamento' in df_enhanced.columns
    assert 'ITA_x_ITE' in df_enhanced.columns

def test_model_improvement():
    """Testa que modelo com saneamento é melhor."""
    r2_baseline = train_baseline_model(X_baseline, y)
    r2_enhanced = train_enhanced_model(X_enhanced, y)

    assert r2_enhanced > r2_baseline  # Deve melhorar
    assert r2_enhanced - r2_baseline > 0.1  # Melhoria > 10%
```

---

#### 7.2 Validação de Dados
**Objetivo:** Garantir qualidade dos dados extraídos.

**Checks:**
```python
def validate_sanitation_data(df):
    """Valida dados de saneamento."""
    issues = []

    # 1. Valores dentro do range esperado (0-100)
    for col in ['ITA', 'ITE', 'IUE', 'ITR']:
        if (df[col] < 0).any() or (df[col] > 100).any():
            issues.append(f"{col} tem valores fora do range [0, 100]")

    # 2. Sem valores faltantes críticos
    critical_cols = ['cidade', 'ano', 'ITA', 'ranking_geral']
    for col in critical_cols:
        if df[col].isnull().any():
            issues.append(f"{col} tem valores faltantes")

    # 3. Anos esperados (2021-2025)
    if not set(df['ano'].unique()).issubset({2021, 2022, 2023, 2024, 2025}):
        issues.append("Anos fora do range esperado")

    # 4. 100 cidades por ano
    cities_per_year = df.groupby('ano').size()
    if not (cities_per_year == 100).all():
        issues.append("Não há 100 cidades em todos os anos")

    if issues:
        raise ValueError(f"Validação falhou:\n" + "\n".join(issues))

    return True
```

---

#### 7.3 Performance Benchmarks
**Objetivo:** Documentar melhorias quantitativas.

**Métricas a Documentar:**
```python
benchmark_results = {
    'baseline': {
        'Linear Regression': {'R²': 0.65, 'MSE': 0.25, 'MAE': 0.18},
        'Random Forest': {'R²': 0.72, 'MSE': 0.20, 'MAE': 0.15},
        'XGBoost': {'R²': 0.74, 'MSE': 0.19, 'MAE': 0.14}
    },
    'enhanced': {
        'Linear Regression': {'R²': 0.78, 'MSE': 0.16, 'MAE': 0.13},
        'Random Forest': {'R²': 0.85, 'MSE': 0.11, 'MAE': 0.09},
        'XGBoost': {'R²': 0.87, 'MSE': 0.10, 'MAE': 0.08}
    },
    'improvement': {
        'Linear Regression': {'R²': +0.13, 'MSE': -0.09, 'MAE': -0.05},
        'Random Forest': {'R²': +0.13, 'MSE': -0.09, 'MAE': -0.06},
        'XGBoost': {'R²': +0.13, 'MSE': -0.09, 'MAE': -0.06}
    }
}
```

**Salvar em:** `reports/benchmark_results.json`

---

### Fase 8: Documentação e Deploy (1 dia)

#### 8.1 Documentação Técnica
**Objetivo:** Documentar todo o processo.

**Arquivos a Criar:**

**1. SANITATION_GUIDE.md**
- Visão geral da integração
- Como usar os novos dashboards
- Interpretação de indicadores (ITA, ITE, etc.)

**2. ML_IMPROVEMENTS.md**
- Explicação técnica das melhorias
- Tabelas de performance
- Feature importance ranking

**3. DATA_DICTIONARY.md**
- Descrição de todos os 24 indicadores
- Fórmulas de cálculo (se disponível)
- Fonte dos dados

---

#### 8.2 Atualizar README
**Objetivo:** Documentar novas funcionalidades.

**Seções a Adicionar:**
```markdown
## 🌊 Integração com Ranking de Saneamento

O AquaGuard agora integra dados do Ranking de Saneamento Básico no Brasil:

- **100 cidades** × **5 anos** (2021-2025)
- **24 indicadores** de qualidade de água e esgoto
- **Correlação** entre infraestrutura sanitária e qualidade da água

### Melhorias nos Modelos de ML

| Modelo | R² (Antes) | R² (Depois) | Melhoria |
|--------|------------|-------------|----------|
| Linear Regression | 0.65 | 0.78 | +20% |
| Random Forest | 0.72 | 0.85 | +18% |
| XGBoost | 0.74 | 0.87 | +18% |

### Novos Dashboards

- **📊 Ranking de Saneamento**: Visualize indicadores por cidade
- **🔬 Correlação**: Analise impacto de saneamento na qualidade da água
- **🤖 ML Aprimorado**: Previsões mais precisas com features de saneamento
```

---

#### 8.3 Deploy e Configuração
**Objetivo:** Preparar para produção.

**Checklist:**

✅ **Dados:**
- [ ] PDFs de ranking armazenados em `data/ranking_saneamento/`
- [ ] Tabela `ranking_saneamento` criada no MySQL
- [ ] Dados carregados (100 cidades × 5 anos)

✅ **Código:**
- [ ] Todos os testes passando
- [ ] Documentação completa
- [ ] Code review realizado

✅ **Performance:**
- [ ] Cache de embeddings funcionando
- [ ] Modelos salvos em `models/`
- [ ] Tempo de carregamento < 10s

✅ **Streamlit Cloud:**
- [ ] Secrets configurados
- [ ] Database conectado
- [ ] App deployado e funcionando

---

## 💻 Código de Exemplo

### Exemplo Completo: Pipeline de Treinamento

```python
# pipeline_sanitation_ml.py

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_squared_error, mean_absolute_error
import joblib

# =====================================================================
# 1. CARREGAR E PREPARAR DADOS
# =====================================================================

def load_merged_data():
    """Carrega dados de sensores + saneamento."""
    from src.database_llm import load_data_from_mysql

    # Query SQL que faz join
    query = """
    SELECT
        s.id,
        s.timestamp,
        s.cidade,
        YEAR(s.timestamp) as ano,
        s.h2s,
        s.od,
        s.ph,
        s.temperatura,
        s.turbidez,
        r.ITA,
        r.IUA,
        r.ITE,
        r.IUE,
        r.ITR,
        r.IITH,
        r.IIPH,
        r.ranking_geral
    FROM sensores_leituras s
    LEFT JOIN ranking_saneamento r
        ON s.cidade = r.cidade
        AND YEAR(s.timestamp) = r.ano
    WHERE s.timestamp >= '2021-01-01'
        AND r.ITA IS NOT NULL  -- Apenas dados com saneamento
    """

    df = load_data_from_mysql(query)
    return df

# =====================================================================
# 2. FEATURE ENGINEERING
# =====================================================================

def create_sanitation_features(df):
    """Cria features derivadas de saneamento."""
    df_enhanced = df.copy()

    # 1. Score agregado de saneamento
    df_enhanced['score_saneamento'] = (
        0.3 * df['ITA'] +  # Tratamento água
        0.3 * df['ITE'] +  # Tratamento esgoto
        0.2 * df['IUE'] +  # Uso esgoto
        0.2 * df['ITR']    # Tratamento reuso
    ) / 100

    # 2. Produto de indicadores relacionados
    df_enhanced['ITA_x_ITE'] = df['ITA'] * df['ITE']

    # 3. Razão água/esgoto
    df_enhanced['ratio_agua_esgoto'] = df['ITA'] / (df['ITE'] + 1)

    # 4. Investimento per capita normalizado
    df_enhanced['IIPH_norm'] = (df['IIPH'] - df['IIPH'].mean()) / df['IIPH'].std()

    # 5. Deltas temporais (variação ano a ano)
    df_enhanced = df_enhanced.sort_values(['cidade', 'ano'])
    df_enhanced['delta_ITA'] = df_enhanced.groupby('cidade')['ITA'].diff()
    df_enhanced['delta_h2s'] = df_enhanced.groupby('cidade')['h2s'].diff()

    # 6. Categorias
    df_enhanced['ITA_nivel'] = pd.cut(
        df['ITA'],
        bins=[0, 50, 80, 100],
        labels=[0, 1, 2]  # Crítico, Regular, Bom
    ).astype(int)

    # 7. Lags (histórico)
    df_enhanced['ITA_lag1'] = df_enhanced.groupby('cidade')['ITA'].shift(1)

    # Remover NaNs criados por diff() e shift()
    df_enhanced = df_enhanced.dropna()

    return df_enhanced

# =====================================================================
# 3. TREINAMENTO DE MODELOS
# =====================================================================

def train_baseline_model(X_train, X_test, y_train, y_test):
    """Treina modelo baseline (sem saneamento)."""
    print("\n" + "="*60)
    print("BASELINE MODEL (Sem Features de Saneamento)")
    print("="*60)

    # Features baseline: apenas sensores
    baseline_features = ['ph', 'temperatura', 'od', 'turbidez']
    X_train_baseline = X_train[baseline_features]
    X_test_baseline = X_test[baseline_features]

    # Treinar Random Forest
    rf_baseline = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    )

    rf_baseline.fit(X_train_baseline, y_train)
    y_pred = rf_baseline.predict(X_test_baseline)

    # Avaliar
    r2 = r2_score(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mse)

    print(f"Random Forest (Baseline):")
    print(f"  R² Score:  {r2:.4f}")
    print(f"  MSE:       {mse:.4f}")
    print(f"  RMSE:      {rmse:.4f}")
    print(f"  MAE:       {mae:.4f}")

    return rf_baseline, r2, mse, mae

def train_enhanced_model(X_train, X_test, y_train, y_test):
    """Treina modelo com features de saneamento."""
    print("\n" + "="*60)
    print("ENHANCED MODEL (Com Features de Saneamento)")
    print("="*60)

    # Features completas: sensores + saneamento + derivadas
    enhanced_features = [
        # Sensores
        'ph', 'temperatura', 'od', 'turbidez',
        # Saneamento original
        'ITA', 'ITE', 'IUE', 'ITR', 'IITH', 'IIPH',
        # Derivadas
        'score_saneamento', 'ITA_x_ITE', 'ratio_agua_esgoto',
        'IIPH_norm', 'delta_ITA', 'ITA_nivel', 'ITA_lag1'
    ]

    X_train_enhanced = X_train[enhanced_features]
    X_test_enhanced = X_test[enhanced_features]

    # Hyperparameter tuning com GridSearchCV
    param_grid = {
        'n_estimators': [100, 200],
        'max_depth': [15, 20],
        'min_samples_split': [2, 5],
        'min_samples_leaf': [1, 2]
    }

    rf_enhanced = RandomForestRegressor(random_state=42, n_jobs=-1)

    grid_search = GridSearchCV(
        rf_enhanced,
        param_grid,
        cv=5,
        scoring='r2',
        verbose=1,
        n_jobs=-1
    )

    print("Executando GridSearchCV (pode demorar alguns minutos)...")
    grid_search.fit(X_train_enhanced, y_train)

    print(f"\nMelhores parâmetros: {grid_search.best_params_}")
    print(f"Melhor R² (CV):      {grid_search.best_score_:.4f}")

    # Modelo final
    best_rf = grid_search.best_estimator_
    y_pred = best_rf.predict(X_test_enhanced)

    # Avaliar
    r2 = r2_score(y_test, y_pred)
    mse = mean_squared_error(y_test, y_pred)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mse)

    print(f"\nRandom Forest (Enhanced):")
    print(f"  R² Score:  {r2:.4f}")
    print(f"  MSE:       {mse:.4f}")
    print(f"  RMSE:      {rmse:.4f}")
    print(f"  MAE:       {mae:.4f}")

    # Feature Importance
    importances = pd.DataFrame({
        'feature': enhanced_features,
        'importance': best_rf.feature_importances_
    }).sort_values('importance', ascending=False)

    print("\nTop 10 Features Mais Importantes:")
    print(importances.head(10).to_string(index=False))

    return best_rf, r2, mse, mae, importances

# =====================================================================
# 4. PIPELINE PRINCIPAL
# =====================================================================

def main():
    """Pipeline completo de treinamento."""

    print("="*60)
    print("PIPELINE DE TREINAMENTO - SANEAMENTO + SENSORES")
    print("="*60)

    # 1. Carregar dados
    print("\n1. Carregando dados...")
    df = load_merged_data()
    print(f"   Total de registros: {len(df)}")
    print(f"   Período: {df['ano'].min()} - {df['ano'].max()}")
    print(f"   Cidades: {df['cidade'].nunique()}")

    # 2. Feature engineering
    print("\n2. Criando features...")
    df = create_sanitation_features(df)
    print(f"   Features criadas: {df.shape[1]} colunas")

    # 3. Preparar dados
    print("\n3. Preparando dados para treinamento...")

    # Separar features e target
    feature_cols = [
        'ph', 'temperatura', 'od', 'turbidez',
        'ITA', 'ITE', 'IUE', 'ITR', 'IITH', 'IIPH',
        'score_saneamento', 'ITA_x_ITE', 'ratio_agua_esgoto',
        'IIPH_norm', 'delta_ITA', 'ITA_nivel', 'ITA_lag1'
    ]

    X = df[feature_cols]
    y = df['h2s']

    # Split train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size=0.2,
        random_state=42,
        shuffle=True
    )

    print(f"   Train samples: {len(X_train)}")
    print(f"   Test samples:  {len(X_test)}")

    # 4. Treinar baseline
    print("\n4. Treinando modelo baseline...")
    rf_baseline, r2_baseline, mse_baseline, mae_baseline = train_baseline_model(
        X_train, X_test, y_train, y_test
    )

    # 5. Treinar enhanced
    print("\n5. Treinando modelo com saneamento...")
    rf_enhanced, r2_enhanced, mse_enhanced, mae_enhanced, importances = train_enhanced_model(
        X_train, X_test, y_train, y_test
    )

    # 6. Comparação
    print("\n" + "="*60)
    print("COMPARAÇÃO: BASELINE vs ENHANCED")
    print("="*60)

    improvement_r2 = r2_enhanced - r2_baseline
    improvement_pct = (improvement_r2 / r2_baseline) * 100

    print(f"\nR² Score:")
    print(f"  Baseline:  {r2_baseline:.4f}")
    print(f"  Enhanced:  {r2_enhanced:.4f}")
    print(f"  Melhoria:  {improvement_r2:.4f} ({improvement_pct:.1f}%)")

    print(f"\nMSE:")
    print(f"  Baseline:  {mse_baseline:.4f}")
    print(f"  Enhanced:  {mse_enhanced:.4f}")
    print(f"  Redução:   {mse_baseline - mse_enhanced:.4f}")

    print(f"\nMAE:")
    print(f"  Baseline:  {mae_baseline:.4f}")
    print(f"  Enhanced:  {mae_enhanced:.4f}")
    print(f"  Redução:   {mae_baseline - mae_enhanced:.4f}")

    # 7. Salvar modelos
    print("\n6. Salvando modelos...")
    joblib.dump(rf_baseline, 'models/rf_baseline.pkl')
    joblib.dump(rf_enhanced, 'models/rf_enhanced.pkl')
    importances.to_csv('reports/feature_importances.csv', index=False)

    print("   ✅ Modelos salvos em models/")
    print("   ✅ Feature importances salvas em reports/")

    print("\n" + "="*60)
    print("PIPELINE CONCLUÍDO COM SUCESSO!")
    print("="*60)

    return {
        'baseline': {'model': rf_baseline, 'r2': r2_baseline, 'mse': mse_baseline, 'mae': mae_baseline},
        'enhanced': {'model': rf_enhanced, 'r2': r2_enhanced, 'mse': mse_enhanced, 'mae': mae_enhanced},
        'improvement': {'r2': improvement_r2, 'pct': improvement_pct},
        'importances': importances
    }

if __name__ == "__main__":
    results = main()
```

### Como Executar

```bash
# 1. Instalar dependências (se necessário)
poetry install

# 2. Certificar que dados estão carregados no MySQL
poetry run python scripts/load_sanitation_data.py

# 3. Executar pipeline de treinamento
poetry run python pipeline_sanitation_ml.py

# 4. Ver resultados
cat reports/feature_importances.csv
```

---

## 📊 Melhorias Esperadas

### Quantitativas

| Métrica | Baseline | Enhanced | Melhoria |
|---------|----------|----------|----------|
| **R² Score** | 0.72 | 0.85 | **+18%** |
| **MSE** | 0.20 | 0.11 | **-45%** |
| **MAE** | 0.15 | 0.09 | **-40%** |
| **RMSE** | 0.45 | 0.33 | **-27%** |

### Qualitativas

✅ **Interpretabilidade:**
- Feature importance revela quais indicadores de saneamento mais impactam
- Gestores podem priorizar investimentos baseado em dados

✅ **Insights Acionáveis:**
- "Cidades com ITA < 50 têm H2S 3x maior"
- "Cada +10 pontos em ITE reduz risco de contaminação em 15%"

✅ **Contexto Enriquecido:**
- LLM pode responder perguntas sobre saneamento
- Análises comparativas entre cidades

✅ **Credibilidade:**
- Modelos baseados em dados oficiais de saneamento
- Correlações validadas estatisticamente

---

## 🎯 Checklist de Implementação

### Fase 1: Dados ☐
- [ ] Extrair tabelas dos PDFs de ranking
- [ ] Criar tabela `ranking_saneamento` no MySQL
- [ ] Carregar dados (100 cidades × 5 anos)
- [ ] Validar qualidade dos dados
- [ ] Fazer join com dados de sensores

### Fase 2: Análise ☐
- [ ] Estatísticas descritivas
- [ ] Matriz de correlação
- [ ] Scatter plots (ITA vs H2S, etc.)
- [ ] Análise temporal (2021-2025)
- [ ] Documentar insights principais

### Fase 3: Features ☐
- [ ] Criar features derivadas (20+)
- [ ] Feature selection (top 15)
- [ ] Validar features (sem NaNs críticos)

### Fase 4: ML ☐
- [ ] Treinar modelos baseline (sem saneamento)
- [ ] Treinar modelos enhanced (com saneamento)
- [ ] Cross-validation (K-Fold)
- [ ] Hyperparameter tuning (GridSearchCV)
- [ ] Feature importance analysis
- [ ] Salvar modelos treinados

### Fase 5: Dashboards ☐
- [ ] Criar `pages/sanitation_ranking_page.py`
- [ ] Criar `pages/correlation_analysis_page.py`
- [ ] Atualizar `pages/ml_analysis_page.py`
- [ ] Integrar em `app.py` sidebar

### Fase 6: LLM ☐
- [ ] Adicionar PDFs ao RAG
- [ ] Criar prompts especializados
- [ ] Testar queries de exemplo
- [ ] Adicionar selector de base de conhecimento

### Fase 7: Testes ☐
- [ ] Testes unitários (extração, features, modelos)
- [ ] Validação de dados
- [ ] Performance benchmarks
- [ ] Documentar resultados

### Fase 8: Deploy ☐
- [ ] Criar documentação (SANITATION_GUIDE.md)
- [ ] Atualizar README
- [ ] Deploy no Streamlit Cloud
- [ ] Validação final em produção

---

## 📚 Referências e Recursos

### Técnicas de ML

**R² (Coeficiente de Determinação):**
- [Sklearn: R² Score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.r2_score.html)
- [Interpretação de R²](https://en.wikipedia.org/wiki/Coefficient_of_determination)

**Random Forest:**
- [Sklearn: RandomForestRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestRegressor.html)
- [Understanding Random Forests](https://www.stat.berkeley.edu/~breiman/RandomForests/cc_home.htm)

**Gradient Boosting:**
- [XGBoost Documentation](https://xgboost.readthedocs.io/)
- [LightGBM Documentation](https://lightgbm.readthedocs.io/)

**Feature Importance:**
- [Sklearn: Feature Importances](https://scikit-learn.org/stable/auto_examples/ensemble/plot_forest_importances.html)
- [SHAP Values](https://github.com/slundberg/shap)

### Correlação

**Pearson vs Spearman:**
- [Scipy: Pearson Correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.pearsonr.html)
- [Scipy: Spearman Correlation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.spearmanr.html)

### Saneamento Básico

**Indicadores (ITA, ITE, etc.):**
- Baseados em normas da ANA (Agência Nacional de Águas)
- SNIS (Sistema Nacional de Informações sobre Saneamento)

---

## ❓ FAQ

**Q: Por que R² pode ser negativo?**
A: R² < 0 significa que o modelo é pior que usar simplesmente a média dos dados. Acontece quando o modelo está muito mal ajustado.

**Q: Qual a diferença entre MSE e MAE?**
A: MSE penaliza erros grandes (eleva ao quadrado), enquanto MAE trata todos os erros igualmente (valor absoluto). Use MSE quando outliers são problemáticos.

**Q: Random Forest ou XGBoost?**
A: Random Forest é mais robusto e fácil de usar. XGBoost pode ter melhor performance, mas requer mais tuning. Comece com Random Forest.

**Q: Quantas features devo usar?**
A: Regra geral: n_samples > 10 × n_features. Se tiver 1000 samples, use no máximo 100 features. Use feature selection para reduzir.

**Q: Como interpretar feature importance?**
A: Valores somam 1.0 (100%). Feature com 0.30 = contribui 30% para as previsões. Foque nas top 10-15 features.

**Q: ITA alto sempre significa H2S baixo?**
A: Não necessariamente! Correlação ≠ causalidade. Use modelos de ML para capturar relações não lineares e interações.

---

## 🏁 Conclusão

Este plano fornece um roadmap completo para integrar dados de saneamento ao AquaGuard, com:

✅ **Explicações claras** de técnicas de ML (R², Random Forest, etc.)
✅ **Pipeline end-to-end** (dados → features → modelos → dashboards)
✅ **Código de exemplo** pronto para executar
✅ **Melhorias esperadas** quantificadas (+18% R²)
✅ **Checklist detalhado** para acompanhar progresso

**Próximos Passos:**
1. Revisar e aprovar este plano
2. Começar pela Fase 1 (Extração de Dados)
3. Iterar e ajustar conforme necessário

**Tempo Estimado Total:** 8-10 dias de trabalho

---

*Última atualização: 2025-01-18*
*Versão: 1.0.0*
*Status: ✅ Pronto para Implementação*
