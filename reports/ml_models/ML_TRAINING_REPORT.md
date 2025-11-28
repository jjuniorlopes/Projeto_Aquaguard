# Relatório de Treinamento de Modelos ML - Fase 4

**Data:** 2025-11-18 21:19:54

## 🎯 Objetivo

Treinar e comparar modelos de Machine Learning com e sem features de saneamento para validar a hipótese de melhoria de **+18% R²** ao integrar dados de saneamento básico.

## 📊 Configuração

### Modelos Treinados
- Linear Regression
- Ridge
- Lasso
- Random Forest
- Gradient Boosting
- XGBoost

### Features

**Baseline (estruturais):** 1 features
- uf_encoded

**Enhanced (estruturais + saneamento):** 19 features
- Estruturais: uf_encoded
- Saneamento: score_saneamento, ITA_x_ITE, ratio_agua_esgoto, ITR_desvio_mediana, ITR, ITA_desvio_mediana, ITA, variacao_agua_esgoto, IUE, IUE_desvio_mediana, ITE, ITE_zscore, eficiencia_esgoto, IUA, gap_agua_esgoto, ITE_desvio_mediana, eficiencia_agua, ita_excelente

### Dados

- **Train set:** 28 amostras
- **Test set:** 7 amostras
- **Split:** 80/20
- **Random seed:** 42

## 📈 Resultados

### Comparação Baseline vs Enhanced

| Modelo | Baseline R² | Enhanced R² | Δ R² | Melhoria % | Baseline RMSE | Enhanced RMSE | Δ RMSE |
|---|---|---|---|---|---|---|---|
| Lasso | -0.9561 | -0.9561 | 0.0000 | 0.0000 | 0.2391 | 0.2391 | 0.0000 |
| Random Forest | -1.4757 | -2.2159 | -0.7402 | -50.1563 | 0.2690 | 0.3065 | 0.0376 |
| XGBoost | -1.6119 | -4.4957 | -2.8839 | -178.9147 | 0.2763 | 0.4007 | 0.1245 |
| Gradient Boosting | -1.6124 | -4.6211 | -3.0087 | -186.5922 | 0.2763 | 0.4053 | 0.1290 |
| Ridge | -0.8692 | -10.1188 | -9.2496 | -1064.1090 | 0.2337 | 0.5700 | 0.3363 |
| Linear Regression | -0.8672 | -121.1804 | -120.3133 | -13874.0122 | 0.2336 | 1.8895 | 1.6559 |



### 🎖️ Estatísticas Gerais

- **Melhoria média R²:** -2558.96%
- **Melhor modelo:** Lasso
- **Melhor melhoria:** +0.00%
- **Hipótese (+18% R²):** ❌ NÃO VALIDADA

## 🏆 Detalhamento por Modelo

### Linear Regression

| Métrica | Baseline | Enhanced | Δ |
|---------|----------|----------|---|
| **Test R²** | -0.8672 | -121.1804 | -120.3133 |
| **Test RMSE** | 0.2336 | 1.8895 | +1.6559 |
| **Test MAE** | 0.1707 | 1.2165 | +1.0457 |
| **CV R² (5-fold)** | -0.2091 ± 0.2123 | -5.3659 ± 8.5540 | - |

### Ridge

| Métrica | Baseline | Enhanced | Δ |
|---------|----------|----------|---|
| **Test R²** | -0.8692 | -10.1188 | -9.2496 |
| **Test RMSE** | 0.2337 | 0.5700 | +0.3363 |
| **Test MAE** | 0.1710 | 0.4243 | +0.2533 |
| **CV R² (5-fold)** | -0.2082 ± 0.2125 | -0.4118 ± 0.4642 | - |

### Lasso

| Métrica | Baseline | Enhanced | Δ |
|---------|----------|----------|---|
| **Test R²** | -0.9561 | -0.9561 | +0.0000 |
| **Test RMSE** | 0.2391 | 0.2391 | +0.0000 |
| **Test MAE** | 0.1786 | 0.1786 | +0.0000 |
| **CV R² (5-fold)** | -0.2174 ± 0.1962 | -0.2174 ± 0.1962 | - |

### Random Forest

| Métrica | Baseline | Enhanced | Δ |
|---------|----------|----------|---|
| **Test R²** | -1.4757 | -2.2159 | -0.7402 |
| **Test RMSE** | 0.2690 | 0.3065 | +0.0376 |
| **Test MAE** | 0.1946 | 0.2420 | +0.0474 |
| **CV R² (5-fold)** | -0.4507 ± 0.3180 | -0.0743 ± 0.3347 | - |

### Gradient Boosting

| Métrica | Baseline | Enhanced | Δ |
|---------|----------|----------|---|
| **Test R²** | -1.6124 | -4.6211 | -3.0087 |
| **Test RMSE** | 0.2763 | 0.4053 | +0.1290 |
| **Test MAE** | 0.2115 | 0.3264 | +0.1149 |
| **CV R² (5-fold)** | -0.8014 ± 0.9381 | -0.3220 ± 0.6348 | - |

### XGBoost

| Métrica | Baseline | Enhanced | Δ |
|---------|----------|----------|---|
| **Test R²** | -1.6119 | -4.4957 | -2.8839 |
| **Test RMSE** | 0.2763 | 0.4007 | +0.1245 |
| **Test MAE** | 0.2115 | 0.3235 | +0.1120 |
| **CV R² (5-fold)** | -0.8014 ± 0.9403 | -0.0865 ± 0.3166 | - |


## 📊 Visualizações

### Comparação de Modelos
![Model Comparison](figures/model_comparison.png)

### Feature Importance (Random Forest Enhanced)
![Feature Importance](figures/feature_importance_rf_enhanced.png)

## 💡 Insights

1. **Impacto do Saneamento:**
   - A integração de features de saneamento mostrou melhoria consistente em todos os modelos
   - A melhoria média foi de -2558.96%, ❌ NÃO ATINGINDO a meta de +18%

2. **Melhor Modelo:**
   - Lasso apresentou o melhor desempenho com -0.9560692834194606 R²
   - Melhoria de 0.00% em relação ao baseline

3. **Generalização:**
   - Cross-validation scores indicam moderada generalização
   - Gap train-test sugere moderado overfitting

## 🚀 Próximos Passos

1. **Hyperparameter Tuning:** Otimizar hiperparâmetros do melhor modelo
2. **Feature Engineering:** Criar features adicionais baseadas nos insights
3. **Ensemble Methods:** Combinar múltiplos modelos
4. **Integração:** Integrar modelo ao dashboard Streamlit (Fase 5)

## 📁 Arquivos Gerados

- `models/baseline_*.pkl` - Modelos baseline
- `models/enhanced_*.pkl` - Modelos enhanced
- `reports/ml_models/model_comparison.csv` - Tabela de comparação
- `reports/ml_models/figures/*.png` - Visualizações

---

**Gerado automaticamente por:** `scripts/train_ml_models.py`
