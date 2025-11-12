# Dicionário de Dados - AquaGuard

## Tabela: sensores_leituras

Esta tabela contém as leituras dos sensores do sistema AquaGuard, capturando dados de qualidade da água e condições ambientais.

### Estrutura da Tabela

| Campo | Tipo | Nulo | Chave | Descrição |
|-------|------|------|-------|-----------|
| ID | int(10) unsigned | NO | PRI | Identificador único da leitura (auto incremento) |
| DATA_REGISTRO | datetime | YES | - | Data e hora do registro da leitura |
| DATA_ENVIO | varchar(255) | YES | - | Data e hora do envio dos dados (formato ISO 8601) |
| TEMPERATURA | double | YES | - | Temperatura da água em graus Celsius (°C) |
| PH | double | YES | - | Potencial Hidrogeniônico (escala de acidez/alcalinidade) |
| H2S | double | YES | - | Concentração de Sulfeto de Hidrogênio (ppm ou mg/L) |
| VEL_VENTO | double | YES | - | Velocidade do vento em m/s ou km/h |
| PAS | double | YES | - | Pressão Arterial Sistólica (mmHg) |
| PAD | double | YES | - | Pressão Arterial Diastólica (mmHg) |
| OD_SAT | double | YES | - | Oxigênio Dissolvido - Saturação (%) |
| OD_MGL | double | YES | - | Oxigênio Dissolvido em mg/L |
| LOCAL | varchar(255) | YES | - | Identificação do ponto de coleta |

### Amostra dos Dados

```
ID  DATA_REGISTRO        DATA_ENVIO              TEMPERATURA  PH    H2S   VEL_VENTO  PAS     PAD     OD_SAT  OD_MGL  LOCAL
1   2025-10-20 09:48:13  2025-10-20T12:48:41Z   31.76        4.56  3.66  6.6        136.89  91.46   41.00   2.10    PONTO A
2   2025-10-20 09:47:42  2025-10-20T12:48:10Z   30.67        4.83  1.96  8.0        132.84  83.98   45.54   2.55    PONTO A
3   2025-10-20 09:47:12  2025-10-20T12:47:40Z   29.63        5.09  4.32  5.1        135.59  93.94   49.88   2.99    PONTO A
```

## Variáveis para Análise

### Variáveis Temporais
- **DATA_REGISTRO**: Timestamp da medição
- **DATA_ENVIO**: Timestamp do envio (pode haver latência)

### Variáveis de Qualidade da Água
- **TEMPERATURA**: Importante para análise de ecossistemas aquáticos
- **PH**: Indicador crítico de qualidade da água (ideal: 6.5-8.5)
- **H2S**: Gás tóxico que indica decomposição anaeróbica
- **OD_SAT**: Saturação de oxigênio dissolvido (% - ideal > 80%)
- **OD_MGL**: Concentração absoluta de oxigênio (ideal > 5 mg/L)

### Variáveis Ambientais
- **VEL_VENTO**: Pode afetar a oxigenação da água
- **PAS/PAD**: Pressão atmosférica (pode influenciar medições)

### Variáveis Categóricas
- **LOCAL**: Identificação geográfica do ponto de medição

## Considerações para Machine Learning

### Possíveis Objetivos de Modelagem

1. **Predição de Qualidade da Água**
   - Target: OD_SAT, PH, ou classificação binária (boa/ruim)
   - Features: TEMPERATURA, VEL_VENTO, H2S, etc.

2. **Detecção de Anomalias**
   - Identificar leituras anômalas que podem indicar problemas
   - Métodos: Isolation Forest, Autoencoder, etc.

3. **Séries Temporais**
   - Previsão de tendências de qualidade da água
   - Análise de sazonalidade

4. **Classificação de Locais**
   - Agrupar pontos de coleta por características similares
   - Clustering ou classificação supervisionada

### Features Engineering Sugeridas

- Diferença temporal entre DATA_REGISTRO e DATA_ENVIO
- Hora do dia / Dia da semana
- Razão OD_SAT/OD_MGL
- Temperatura normalizada por local
- Médias móveis das variáveis
- Lag features para séries temporais
- Interações entre variáveis (ex: TEMPERATURA * PH)

### Considerações de Qualidade

- Verificar valores nulos
- Identificar outliers (ex: PH < 0 ou PH > 14)
- Validar consistência entre OD_SAT e OD_MGL
- Analisar padrões temporais de missing data
- Verificar se há múltiplos pontos de coleta (LOCAL)

## Referências de Qualidade da Água

### Valores de Referência (CONAMA 357/2005)

- **pH**: 6.0 a 9.0
- **OD**: ≥ 5 mg/L (Classe 2) ou ≥ 6 mg/L (Classe 1)
- **Temperatura**: Variação natural do corpo d'água
- **H2S**: Não detectável (tóxico em concentrações baixas)
