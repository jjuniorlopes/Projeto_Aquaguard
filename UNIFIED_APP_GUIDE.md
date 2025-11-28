# 🌊 AquaGuard - Aplicação Unificada

## Visão Geral

A aplicação AquaGuard agora está **totalmente integrada** em um único app Streamlit com navegação por páginas, proporcionando uma experiência muito melhor e mais profissional.

---

## 🎯 O Que Mudou?

### Antes (2 Apps Separados)

```
streamlit_app/
├── app.py          # Dashboard de visualização
└── app_ml.py       # ML + LLM Agent
```

**Problemas:**
- ❌ Duas aplicações separadas
- ❌ Precisa rodar 2 comandos diferentes
- ❌ Interfaces inconsistentes
- ❌ Difícil navegar entre funcionalidades

### Agora (1 App Unificado)

```
app.py              # App principal unificado
pages/
├── dashboard_page.py         # Visualização de dados
├── ml_analysis_page.py       # Machine Learning
├── llm_agent_page.py         # Agente LLM
└── about_page.py             # Sobre o projeto
```

**Benefícios:**
- ✅ Uma única aplicação integrada
- ✅ Um único comando para rodar
- ✅ Interface consistente e profissional
- ✅ Navegação fácil via sidebar
- ✅ Cache compartilhado entre páginas
- ✅ Melhor experiência do usuário

---

## 🚀 Como Usar

### Iniciando a Aplicação

**Um único comando:**

```bash
poetry run streamlit run app.py
```

Ou sem Poetry:

```bash
streamlit run app.py
```

A aplicação abrirá automaticamente no navegador em `http://localhost:8501`

---

## 🧭 Estrutura da Aplicação

### Sidebar (Navegação)

A sidebar contém:

1. **Logo e Título** - AquaGuard
2. **Navegação Principal** - 4 páginas:
   - 📊 Dashboard
   - 🤖 Machine Learning
   - 💬 Agente LLM
   - ℹ️ Sobre
3. **Informações do Sistema**
4. **Valores de Referência** (CONAMA, NR-15)
5. **Ações Rápidas** (Limpar cache, Exportar)

### Páginas

#### 📊 Dashboard

**Funcionalidades:**
- KPIs em tempo real (Temperatura, pH, OD, H₂S)
- Gráficos de séries temporais
- Distribuições de variáveis
- Matriz de correlação
- Análise por local
- Dados brutos com filtros

**Tabs:**
1. Visão Geral
2. Séries Temporais
3. Distribuições
4. Correlações
5. Análise por Local
6. Dados Brutos

**Controles:**
- Slider para limitar registros (100-10000)
- Filtros por local e período
- Download CSV

---

#### 🤖 Machine Learning

**Funcionalidades:**
- Análise Exploratória de Dados (EDA)
- Previsão de H₂S (Regressão)
- Previsão de PAS (Regressão)
- Classificação de Risco (Classificação)

**Tabs:**
1. **Dados & EDA**
   - Visualização de dados brutos e processados
   - Histogramas e boxplots
   - Mapa de correlação

2. **Previsão H₂S**
   - Modelo de regressão para H₂S
   - Métricas: R², MSE, MAE
   - Simulador interativo
   - Análise de importância de features

3. **Previsão PAS**
   - Modelo de regressão para Pressão Arterial
   - Correlação H₂S x Saúde Humana
   - Métricas de performance

4. **Classificação Risco**
   - Classificação de risco (Baixo/Moderado/Alto)
   - Métricas: Acurácia, F1-Score
   - Matriz de confusão

**Simuladores:**
- Ajustar parâmetros via sliders
- Ver previsões em tempo real
- Entender impactos de cada variável

---

#### 💬 Agente LLM

**Funcionalidades:**
- Chat interativo com agente especialista
- Consultas SQL em linguagem natural
- RAG sobre documentos técnicos
- Citações de fontes

**Interface:**
- Chat estilo conversação
- Histórico de mensagens
- Exemplos de perguntas
- Referências expandíveis

**Cache Dashboard:**
- Estatísticas de cache
- Controles de gerenciamento
- Informações sobre benefícios

**Base de Conhecimento:**
- NR-15 Anexo 11
- CONAMA 357
- Documentação H₂S

**Exemplos de Perguntas:**

Análise de Dados:
- "Qual o nível médio de H2S nos últimos 7 dias?"
- "Mostre um ranking dos 10 locais com maior H2S"
- "Qual a correlação entre temperatura e OD?"

Normas:
- "Quais são os limites de pH estabelecidos pela CONAMA?"
- "Qual o limite de tolerância para H2S segundo a NR-15?"

Análise Integrada:
- "Os níveis de H2S estão dentro dos padrões da CONAMA?"
- "Quais locais apresentam risco para vida aquática?"

---

#### ℹ️ Sobre

**Conteúdo:**
- Visão geral do projeto
- Arquitetura do sistema
- Stack tecnológico
- Funcionalidades detalhadas
- Configuração
- Estatísticas
- Documentação
- Roadmap
- Créditos

---

## 🎨 Features da Interface

### Design Consistente

- **Cores:** Azul (#1E88E5) como cor principal
- **Tipografia:** Headers centralizados, sub-headers com descrição
- **Espaçamento:** Dividers entre seções
- **Cards:** Métricas em cards com shadow

### Componentes Reutilizáveis

- Headers padronizados
- Métricas visuais
- Gráficos interativos (Plotly)
- Expanders para informações adicionais

### Responsividade

- Layout wide para aproveitar espaço
- Colunas adaptativas
- Tabs para organizar conteúdo

---

## 📊 Fluxo de Dados

```
┌─────────────────────────────────────────────────┐
│  MySQL Database                                 │
│  (sensores_leituras)                           │
└─────────────┬───────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────────────┐
│  Data Loading & Caching                         │
│  (@st.cache_data)                               │
└─────────────┬───────────────────────────────────┘
              │
              ├──────────────┬────────────┬─────────┐
              ▼              ▼            ▼         ▼
        Dashboard         ML Page    LLM Page   About
        (Plotly)      (Scikit-learn) (Gemini)   (Info)
```

---

## 🔧 Configuração

### Secrets (`.streamlit/secrets.toml`)

```toml
# Google API
GOOGLE_API_KEY = "sua-chave-aqui"

# MySQL
MYSQL_HOST = "localhost"
MYSQL_PORT = 3306
MYSQL_USER = "root"
MYSQL_PASSWORD = "sua-senha"
MYSQL_DATABASE = "aquaguard"

# Tables
TABLE_SENSORES = "sensores_leituras"
```

### Config (`.streamlit/config.toml`)

```toml
[server]
port = 8501
enableCORS = false
enableXsrfProtection = true

[theme]
primaryColor = "#1E88E5"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"
```

---

## 💡 Dicas de Uso

### Performance

1. **Limitar dados no Dashboard**
   - Use o slider para carregar apenas dados necessários
   - Padrão: 1000 registros (bom para análise rápida)

2. **Cache inteligente**
   - Dados são cached por 5 minutos
   - Modelos ML são cached indefinidamente
   - Embeddings são persistidos em disco

3. **Atualizar dados**
   - Botão "🔄 Atualizar Dados" limpa cache
   - Recarrega dados frescos do banco

### Machine Learning

1. **Primeiro acesso**
   - Modelos são treinados on-demand
   - Pode levar 30-60 segundos
   - Resultados são cached

2. **Simuladores**
   - Ajuste sliders para testar cenários
   - Veja previsões em tempo real
   - Entenda relações entre variáveis

### Agente LLM

1. **Primeira pergunta**
   - Pode demorar se cache não existe
   - Embeddings são criados uma vez
   - Perguntas seguintes são instantâneas

2. **Melhores práticas**
   - Seja específico nas perguntas
   - Use os exemplos fornecidos
   - Verifique as citações/referências

---

## 🐛 Troubleshooting

### App não inicia

**Problema:** Erro ao importar módulos

**Solução:**
```bash
poetry install
poetry run streamlit run app.py
```

### Erro de conexão com banco

**Problema:** "Erro ao carregar dados"

**Soluções:**
1. Verificar se MySQL está rodando
2. Conferir credenciais em `secrets.toml`
3. Testar conexão manualmente

### Cache não funciona

**Problema:** Sempre carrega do zero

**Solução:**
```bash
# Limpar cache manualmente
rm -rf data/embedding_cache/

# Reiniciar app
poetry run streamlit run app.py
```

### Quota de API excedida

**Problema:** 429 errors do Google

**Solução:**
1. Cache resolve isso após primeiro uso
2. Aguardar reset de quota (meia-noite PT)
3. Upgrade para tier pago
4. Usar embeddings locais

---

## 📈 Monitoramento

### Métricas da Aplicação

**Dashboard:**
- Número de registros carregados
- Status de conexão com banco
- Qualidade de dados (nulos, outliers)

**ML:**
- R² Score dos modelos
- MSE/MAE para regressão
- Acurácia/F1 para classificação

**LLM:**
- Cache hit rate
- API calls saved
- Tempo de resposta

---

## 🔐 Segurança

### Boas Práticas

1. **Nunca commitar secrets**
   - `.streamlit/secrets.toml` está em `.gitignore`
   - Use variáveis de ambiente em produção

2. **Validação de dados**
   - App valida dados antes de processar
   - Tratamento de erros em todas operações

3. **Cache seguro**
   - Cache de embeddings em `.gitignore`
   - Dados sensíveis não são cached

---

## 🚀 Próximos Passos

### Após Instalação

1. **Explorar Dashboard**
   - Entender os dados disponíveis
   - Identificar padrões e anomalias

2. **Treinar Modelos ML**
   - Executar análises preditivas
   - Usar simuladores

3. **Interagir com Agente**
   - Fazer perguntas sobre dados
   - Consultar normas técnicas

4. **Personalizar**
   - Ajustar cores em `.streamlit/config.toml`
   - Modificar páginas conforme necessidade

### Desenvolvimento Futuro

- Adicionar mais modelos de ML
- Implementar alertas automáticos
- Criar API REST
- Deploy em produção

---

## 📚 Documentação Adicional

| Documento | Descrição |
|-----------|-----------|
| `README.md` | Visão geral do projeto |
| `CACHE_QUICK_START.md` | Guia rápido de cache |
| `EMBEDDING_CACHE_GUIDE.md` | Guia completo de cache |
| `MIGRATION_SUMMARY.md` | Resumo de mudanças |
| `UNIFIED_APP_GUIDE.md` | Este guia |

---

## 💬 Suporte

**Problemas ou dúvidas:**
1. Consultar esta documentação
2. Verificar logs do Streamlit
3. Testar componentes individuais
4. Abrir issue no repositório

---

## 🎉 Conclusão

A aplicação unificada oferece:

✅ **Uma experiência integrada e profissional**
✅ **Fácil navegação entre funcionalidades**
✅ **Performance otimizada com cache**
✅ **Interface consistente e moderna**
✅ **Pronto para produção**

**Aproveite o AquaGuard! 💧🌊**

---

**Comando para iniciar:**

```bash
poetry run streamlit run app.py
```

**Acesse em:** http://localhost:8501

---

Última atualização: 2025-01-12
