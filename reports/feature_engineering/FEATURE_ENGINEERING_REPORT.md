# 📊 Relatório de Feature Engineering - Ranking de Saneamento

**Data:** 2025-11-18 21:06:40

---

## 📋 Resumo

- **Features Originais:** 13
- **Features Criadas:** 25
- **Features Totais:** 38

## 🏆 Top 20 Features por Importância

| # | Feature | Importância |
|---|---------|-------------|
| 13 | ranking_percentile | 0.4624 |
| 1 | ranking_geral | 0.4217 |
| 15 | is_top25 | 0.0584 |
| 14 | is_top10 | 0.0175 |
| 6 | ITR | 0.0098 |
| 28 | ITR_desvio_mediana | 0.0097 |
| 32 | uf_encoded | 0.0017 |
| 26 | ITE_desvio_mediana | 0.0017 |
| 18 | eficiencia_esgoto | 0.0016 |
| 3 | IUA | 0.0015 |
| 8 | ITA_x_ITE | 0.0015 |
| 17 | eficiencia_agua | 0.0015 |
| 30 | ITE_zscore | 0.0014 |
| 9 | ratio_agua_esgoto | 0.0013 |
| 7 | score_saneamento | 0.0012 |
| 29 | ITA_zscore | 0.0012 |
| 4 | ITE | 0.0007 |
| 2 | ITA | 0.0007 |
| 25 | ITA_desvio_mediana | 0.0007 |
| 27 | IUE_desvio_mediana | 0.0007 |

## ✨ Categorias de Features Criadas

### 1. Scores Agregados
- `score_saneamento` - Média ponderada (ITA 30% + ITE 30% + IUE 20% + ITR 20%)
- `eficiencia_agua` - Eficiência de água (ITA 70% + IUA 30%)
- `eficiencia_esgoto` - Eficiência de esgoto (ITE 70% + IUE 30%)

### 2. Interações
- `ITA_x_ITE` - Produto água × esgoto
- `media_harmonica_agua_esgoto` - Média harmônica
- `media_geometrica_agua_esgoto` - Média geométrica

### 3. Gaps e Razões
- `gap_agua_esgoto` - ITA - ITE
- `ratio_agua_esgoto` - ITA / (ITE + 1)
- `variacao_agua_esgoto` - |ITA - ITE|

### 4. Flags Binários
- `bom_saneamento` - ITA >= 80 AND ITE >= 80
- `ita_excelente` - ITA >= 95
- `ita_critico` - ITA < 70
- `is_top10` - Ranking <= 10

### 5. Estatísticas
- `*_desvio_mediana` - Desvio da mediana
- `*_zscore` - Z-score (padronizado)
- `ITA_quartil` - Quartil (1-4)

## 📁 Arquivos Gerados

- `feature_importance_rf.png`
- `rf_feature_importances.csv`
- `rfe_feature_rankings.csv`
- `selected_features.txt`
- `statistical_feature_scores.csv`