# 🤖 Guia de Uso do Agente LLM - AquaGuard

## 📋 Índice

1. [Visão Geral](#visão-geral)
2. [Como Iniciar](#como-iniciar)
3. [Tipos de Perguntas](#tipos-de-perguntas)
4. [Exemplos Práticos](#exemplos-práticos)
5. [Recursos Avançados](#recursos-avançados)
6. [Troubleshooting](#troubleshooting)

---

## 🎯 Visão Geral

O **Agente LLM do AquaGuard** é um assistente inteligente especializado em análise ambiental que combina:

- 🗄️ **Agente SQL**: Consulta dados de sensores ambientais no MySQL
- 📚 **RAG (Retrieval-Augmented Generation)**: Acessa normas técnicas (NR-15, CONAMA 357)
- 🧠 **IA Generativa**: Google Gemini 2.5 Flash com fallback para Ollama
- 💾 **Cache Inteligente**: Reduz custos de API e acelera respostas

### Personas do Agente

O agente atua como um **Engenheiro Ambientalista Sênior** especializado em:
- Controle de emissão de H2S (Sulfeto de Hidrogênio)
- Qualidade da água em rios, córregos e mananciais
- Impacto ambiental na saúde humana
- Legislação ambiental brasileira

---

## 🚀 Como Iniciar

### 1. Pré-requisitos

**Opção A: Usar Google Gemini (Recomendado)**
```bash
# 1. Obter API key em: https://aistudio.google.com/
# 2. Configurar em .streamlit/secrets.toml
GOOGLE_API_KEY = "sua-chave-aqui"
LLM_PROVIDER = "auto"
```

**Opção B: Usar Ollama (Local, sem custos)**
```bash
# MacOS
brew install ollama
ollama serve
ollama pull llama3.2:3b

# Linux
curl -fsSL https://ollama.ai/install.sh | sh
ollama serve
ollama pull llama3.2:3b
```

### 2. Iniciar Aplicação

```bash
# Rodar aplicação
poetry run streamlit run app.py

# Navegar para: 💬 Agente LLM Especialista
```

### 3. Verificar Status

A sidebar mostrará:
- ✅ Status do Google Gemini
- ✅ Status do Ollama (se instalado)
- 📊 Estatísticas de cache

---

## 🎨 Tipos de Perguntas

O agente detecta automaticamente qual sistema usar baseado em palavras-chave:

### 1️⃣ Perguntas SQL (Dados de Sensores)

**Palavras-chave que ativam SQL:**
- Números: "quantos", "média", "máximo", "mínimo"
- Análises: "correlação", "tendência", "comparar"
- Visualizações: "gráfico", "ranking", "top"
- Dados: "registro", "local", "data"

**Indicador:** 🗄️ "Detectada pergunta para base de dados SQL"

### 2️⃣ Perguntas RAG (Normas e Documentos)

**Palavras-chave que ativam RAG:**
- Normas: "NR-15", "CONAMA", "resolução", "norma"
- Conceitos: "o que é", "significado", "importância"
- Limites: "limite", "padrão", "ideal", "valores ideais"
- Documentação: "documento", "legislação", "tabela de parâmetros"

**Indicador:** 📚 "Detectada pergunta para base de conhecimento documental (RAG)"

---

## 💡 Exemplos Práticos

### Análise de Dados (SQL)

#### Exemplo 1: Estatísticas Básicas
```
🧑 Você: Quantos registros de sensores temos no total?

🤖 Agente: Existem 8.547 registros de leituras de sensores
           na tabela sensores_leituras.
```

#### Exemplo 2: Análise de H2S
```
🧑 Você: Qual é o nível médio de H2S registrado nos últimos 30 dias?

🤖 Agente: Nos últimos 30 dias, o nível médio de H2S foi de
           2.34 ppm (partes por milhão), com pico de 8.7 ppm
           no dia 15/11/2025 no local "Córrego Ipiranga".
```

#### Exemplo 3: Ranking (Gera JSON para gráfico)
```
🧑 Você: Mostre um ranking dos 10 locais com maior concentração de H2S

🤖 Agente: {"graph_data": [
             {"local": "Córrego Ipiranga", "h2s_medio": 5.2},
             {"local": "Rio Tietê", "h2s_medio": 4.8},
             {"local": "Lagoa das Garças", "h2s_medio": 3.9},
             ...
           ]}
```

#### Exemplo 4: Correlação
```
🧑 Você: Existe correlação entre temperatura e níveis de H2S?

🤖 Agente: Sim, foi identificada uma correlação positiva moderada
           (r=0.67) entre temperatura e H2S. Temperaturas acima
           de 28°C tendem a apresentar concentrações 45% maiores
           de H2S, devido à maior volatilização do gás.
```

#### Exemplo 5: Impacto na Saúde
```
🧑 Você: Qual a média de pressão arterial em locais com H2S > 3 ppm?

🤖 Agente: Em locais com H2S acima de 3 ppm:
           - PAS média: 138 mmHg (vs 125 mmHg em locais normais)
           - PAD média: 89 mmHg (vs 78 mmHg em locais normais)

           Isso sugere um aumento de 10% na pressão sistólica,
           consistente com estudos sobre exposição a H2S.
```

### Consultas Normativas (RAG)

#### Exemplo 6: Limites NR-15
```
🧑 Você: Qual o limite de tolerância para H2S segundo a NR-15?

🤖 Agente: Segundo a NR-15, Anexo 11 (Agentes Químicos):

           📋 H2S - Sulfeto de Hidrogênio:
           - Limite de Tolerância: 8 ppm (média ponderada - 48h)
           - Valor Teto: 10 ppm (exposição máxima)
           - Nível de Ação: 4 ppm (50% do LT)

           📚 Referência: NR-15-ANEXO-11.pdf, página 3

           ⚠️ Exposições acima desses limites são consideradas
           insalubres de grau máximo.
```

#### Exemplo 7: Padrões CONAMA
```
🧑 Você: Quais são os padrões de pH estabelecidos pela CONAMA 357?

🤖 Agente: Segundo a Resolução CONAMA 357/2005:

           **Águas Doces - Classe 1 (Mais restritiva):**
           - pH: 6,0 a 9,0

           **Águas Doces - Classe 2:**
           - pH: 6,0 a 9,0

           **Águas Doces - Classe 3:**
           - pH: 6,0 a 9,0

           **Águas Salinas - Classe 1:**
           - pH: 6,5 a 8,5

           📚 Referência: RES-35705.pdf, Artigo 15

           💡 Valores fora dessa faixa indicam poluição ou
           alteração ambiental significativa.
```

#### Exemplo 8: Conceitos Técnicos
```
🧑 Você: O que é Oxigênio Dissolvido e qual sua importância?

🤖 Agente: **Oxigênio Dissolvido (OD)** é a quantidade de oxigênio
           gasoso (O₂) presente na água, essencial para:

           🐟 **Vida Aquática:**
           - Peixes precisam de OD > 5 mg/L
           - Valores < 3 mg/L causam estresse
           - Valores < 2 mg/L são letais (hipóxia)

           🌊 **Qualidade da Água:**
           - Indicador de saúde do ecossistema
           - Baixo OD = decomposição anaeróbica → H2S
           - Alto OD = água limpa e oxigenada

           🌡️ **Fatores que afetam:**
           - Temperatura (↑ temp = ↓ OD)
           - Altitude (↑ altitude = ↓ OD)
           - Salinidade (↑ sal = ↓ OD)
           - Poluição orgânica (↑ poluição = ↓ OD)

           📊 **Unidades:**
           - mg/L (miligramas por litro)
           - % de saturação (comparado ao máximo teórico)

           📚 Referência: Documentação_GAS.pdf, seção 2.3
```

### Análise Integrada (SQL + RAG)

#### Exemplo 9: Conformidade Legal
```
🧑 Você: Os níveis de H2S que estamos medindo estão dentro dos
         padrões da NR-15?

🤖 Agente: Análise de Conformidade com NR-15:

           📊 **Dados Medidos (últimos 30 dias):**
           - H2S médio: 2.34 ppm
           - H2S máximo: 8.7 ppm
           - 87% das leituras < 4 ppm
           - 13% das leituras entre 4-8 ppm
           - 0.5% das leituras > 8 ppm

           📋 **Limites NR-15:**
           - Limite de Tolerância: 8 ppm
           - Nível de Ação: 4 ppm

           ✅ **Conclusão:**
           - 99.5% das leituras estão dentro do LT
           - Porém, 13% ultrapassam o Nível de Ação

           ⚠️ **Recomendações:**
           - Investigar os locais com H2S > 4 ppm
           - Implementar medidas preventivas
           - Monitorar trabalhadores expostos
```

#### Exemplo 10: Risco para Vida Aquática
```
🧑 Você: Quais locais apresentam risco para vida aquática segundo
         CONAMA?

🤖 Agente: **Análise de Risco - CONAMA 357/2005:**

           🔴 **ALTO RISCO (3 locais):**
           1. Córrego Ipiranga
              - OD: 1.8 mg/L (< 2 mg/L - Letal)
              - pH: 5.2 (< 6.0 - Fora do padrão)
              - H2S: 6.7 ppm (Tóxico)

           2. Rio Tietê - Trecho Norte
              - OD: 2.1 mg/L (< 3 mg/L - Estresse)
              - pH: 8.9 (Aceitável)
              - H2S: 5.2 ppm (Tóxico)

           🟡 **MÉDIO RISCO (5 locais):**
           - OD entre 3-4 mg/L
           - pH dentro dos limites
           - H2S moderado

           ✅ **BAIXO RISCO (12 locais):**
           - Todos os parâmetros dentro dos padrões

           📋 **Base Legal:**
           - CONAMA 357/2005: OD mínimo = 5 mg/L (Classe 2)
           - CONAMA 357/2005: pH entre 6,0-9,0

           💡 **Ações Recomendadas:**
           - Investigar fontes de poluição (Ipiranga/Tietê)
           - Avaliar lançamento de efluentes
           - Considerar aeração artificial
           - Restauração da mata ciliar
```

---

## 🎯 Recursos Avançados

### 1. Geração de Gráficos (JSON)

Quando solicitar gráficos, rankings ou "top X", o agente retorna JSON:

```json
{
  "graph_data": [
    {"local": "Córrego Ipiranga", "valor": 5.2},
    {"local": "Rio Tietê", "valor": 4.8}
  ]
}
```

Este JSON pode ser processado pela aplicação para criar visualizações interativas.

### 2. Citações e Referências

Perguntas RAG incluem citações dos documentos:

```
📚 Referências:
  • NR-15-ANEXO-11.pdf, página 3: "Limite de tolerância: 8 ppm..."
  • RES-35705.pdf, Artigo 15: "pH entre 6,0 e 9,0 para águas..."
```

### 3. Memória de Conversação

O agente mantém contexto das últimas 5 interações:

```
🧑 Você: Qual a média de H2S?
🤖 Agente: 2.34 ppm

🧑 Você: E nos locais com alta temperatura?
🤖 Agente: [Lembra do contexto anterior e filtra por temperatura]
```

### 4. Tratamento de Erros

O agente traduz erros técnicos para linguagem clara:

```
❌ Erro SQL: "Unknown column 'temperatura_media'"
↓
🤖 Agente: "A coluna 'temperatura_media' não existe.
           A coluna correta é 'TEMPERATURA'."
```

### 5. Análises What-If

```
🧑 Você: O que aconteceria com o OD se a temperatura subir 5°C?

🤖 Agente: Com base na correlação histórica (r=-0.82):

           - Temperatura atual: 24°C → OD: 7.2 mg/L
           - Temperatura +5°C: 29°C → OD estimado: 5.8 mg/L

           Redução de ~20% no OD, aproximando-se do limite
           mínimo CONAMA (5 mg/L).
```

---

## 🔧 Troubleshooting

### Problema 1: "Nenhum LLM disponível"

**Causa:** Nem Gemini nem Ollama estão configurados

**Solução:**
```bash
# Opção A: Configurar Gemini
echo 'GOOGLE_API_KEY = "sua-chave"' >> .streamlit/secrets.toml

# Opção B: Instalar Ollama
brew install ollama
ollama serve
ollama pull llama3.2:3b
```

### Problema 2: "Quota exceeded" (Gemini)

**Causa:** Limite gratuito de API excedido

**Solução:**
- Aguardar reset da quota (meia-noite PT)
- OU usar Ollama como fallback (automático se configurado)
- OU fazer upgrade para tier pago ($0.35/1M tokens)

### Problema 3: Agente não responde corretamente

**Possíveis causas:**
1. Pergunta ambígua
2. Dados não existem no banco
3. Erro de SQL gerado

**Soluções:**
- Reformular pergunta de forma mais específica
- Verificar se os dados existem (`SELECT * FROM sensores_leituras LIMIT 5`)
- Consultar os exemplos acima

### Problema 4: RAG não encontra informações

**Causa:** Palavras-chave não detectadas ou documento não contém info

**Solução:**
- Use palavras-chave específicas: "NR-15", "CONAMA", "limite"
- Pergunte de forma mais genérica: "O que diz a NR-15 sobre H2S?"
- Verifique se o PDF contém a informação procurada

### Problema 5: Resposta muito genérica

**Causa:** Pergunta muito ampla ou dados insuficientes

**Solução:**
- Seja mais específico:
  - ❌ "Fale sobre H2S"
  - ✅ "Qual o nível médio de H2S no Córrego Ipiranga em novembro?"
- Inclua filtros:
  - "nos últimos 7 dias"
  - "no local X"
  - "acima de Y ppm"

---

## 📊 Estrutura de Dados

### Tabela `sensores_leituras`

| Coluna | Tipo | Descrição |
|--------|------|-----------|
| `DATA_REGISTRO` | DATETIME | Data/hora da leitura |
| `DATA_ENVIO` | DATETIME | Data/hora do envio |
| `TEMPERATURA` | DECIMAL | Temperatura (°C) |
| `PH` | DECIMAL | Potencial Hidrogeniônico |
| `H2S` | DECIMAL | Sulfeto de Hidrogênio (ppm) |
| `OD_SAT` | DECIMAL | Oxigênio Dissolvido (% saturação) |
| `OD_MGL` | DECIMAL | Oxigênio Dissolvido (mg/L) |
| `VEL_VENTO` | DECIMAL | Velocidade do vento (m/s) |
| `PAS` | DECIMAL | Pressão Arterial Sistólica (mmHg) |
| `PAD` | DECIMAL | Pressão Arterial Diastólica (mmHg) |
| `LOCAL` | VARCHAR | Nome do local de coleta |

### Documentos RAG

1. **NR-15-ANEXO-11.pdf**
   - Limites de tolerância para agentes químicos
   - Foco em H2S e gases tóxicos
   - Insalubridade ocupacional

2. **RES-35705.pdf** (CONAMA 357/2005)
   - Classificação de águas doces, salobras e salinas
   - Padrões de qualidade (pH, OD, temperatura)
   - Limites por classe de uso

3. **Documentação_GAS.pdf**
   - Especificações técnicas de sensores
   - Métodos de medição
   - Calibração e manutenção

---

## 🎓 Dicas de Uso

### ✅ Boas Práticas

1. **Seja específico**: Inclua datas, locais, parâmetros
2. **Use unidades**: "H2S em ppm", "temperatura em °C"
3. **Peça contexto**: "Comparado com a CONAMA", "segundo a NR-15"
4. **Combine análises**: "H2S acima de 3 ppm E OD abaixo de 5 mg/L"

### ❌ Evite

1. Perguntas muito genéricas: "Fale sobre água"
2. Dados não disponíveis: "Previsão para 2030"
3. Comandos SQL diretos: "SELECT * FROM..."
4. Múltiplas perguntas de uma vez

---

## 📚 Referências

- [NR-15 Completa](http://www.guiatrabalhista.com.br/legislacao/nr/nr15.htm)
- [CONAMA 357/2005](http://conama.mma.gov.br/)
- [Documentação LangChain](https://python.langchain.com/)
- [Google Gemini](https://ai.google.dev/)
- [Ollama](https://ollama.ai/)

---

**Desenvolvido para o Projeto AquaGuard** 🌊💧🌍
