# Guia do Dashboard Streamlit - AquaGuard

## Visão Geral

O dashboard Streamlit do AquaGuard é uma aplicação web interativa que permite visualizar e analisar os dados de qualidade da água em tempo real, sem necessidade de código.

## Como Iniciar o Dashboard

### Opção 1: Usando Makefile (Recomendado)

```bash
make streamlit
```

### Opção 2: Comando Poetry

```bash
poetry run streamlit run streamlit_app/app.py
```

### Opção 3: Dentro do ambiente Poetry

```bash
poetry shell
streamlit run streamlit_app/app.py
```

Após executar qualquer um dos comandos acima, o dashboard será aberto automaticamente no navegador em `http://localhost:8501`

## Funcionalidades do Dashboard

### 1. Visão Geral

A aba "Visão Geral" apresenta:

#### KPIs Principais
- **Temperatura Média**: Média e desvio padrão da temperatura da água
- **pH Médio**: Indicador de acidez/alcalinidade com status (✅ normal ou ⚠️ anormal)
- **OD Saturação**: Percentual de saturação de oxigênio dissolvido
- **OD (mg/L)**: Concentração de oxigênio dissolvido em mg/L
- **H2S Médio**: Concentração de sulfeto de hidrogênio (tóxico)

#### Qualidade dos Dados
- Visualização de valores nulos por coluna
- Estatísticas descritivas de todas as variáveis

#### Gráfico de Dispersão Interativo
- Permite selecionar variáveis para eixos X e Y
- Coloração por local ou outras variáveis
- Linha de tendência automática

### 2. Séries Temporais

Visualização da evolução temporal das variáveis:

**Features**:
- Seleção de variável (TEMPERATURA, PH, OD_SAT, OD_MGL, H2S, VEL_VENTO)
- Opção de mostrar/ocultar pontos
- Linhas de referência para valores ideais (pH e OD_SAT)
- Hover interativo mostrando valores detalhados

**Linhas de Referência**:
- pH: 6.0 (mínimo) e 9.0 (máximo) - CONAMA 357/2005
- OD_SAT: 80% (ideal)

### 3. Distribuições

Análise de distribuição das variáveis:

**Features**:
- Dois histogramas lado a lado
- Seleção independente de variáveis
- 30 bins por padrão para melhor visualização
- Identificação de outliers visuais

### 4. Correlações

Matriz de correlação interativa:

**Variáveis incluídas**:
- TEMPERATURA
- PH
- H2S
- VEL_VENTO
- PAS
- PAD
- OD_SAT
- OD_MGL

**Interpretação**:
- Azul escuro: Correlação negativa forte
- Vermelho escuro: Correlação positiva forte
- Branco: Sem correlação

### 5. Análise por Local

Comparação entre diferentes pontos de coleta:

**Gráficos disponíveis**:
- **Pizza**: Distribuição de leituras por local
- **Box Plot**: Comparação de variáveis entre locais
  - Identifica outliers
  - Mostra mediana, quartis e range

### 6. Dados Brutos

Visualização e exportação dos dados:

**Features**:
- Tabela completa dos dados
- Download em formato CSV
- Filtros por:
  - Local
  - Período (data inicial e final)
  - Número máximo de linhas

**Exportação**:
- Botão "Baixar CSV" gera arquivo com timestamp
- Formato: `aquaguard_data_YYYYMMDD_HHMMSS.csv`

## Controles da Sidebar

### Configurações

**Limite de Registros**:
- Slider de 100 a 10.000 registros
- Controla quantidade de dados carregados
- Impacta performance da aplicação

**Atualizar Dados**:
- Botão para forçar recarga dos dados
- Limpa cache e busca dados atualizados do banco

### Sobre

Informações sobre a aplicação e versão.

### Valores de Referência

Painel expansível com valores de referência CONAMA 357/2005:
- pH: 6.0 - 9.0
- OD: ≥ 5 mg/L (Classe 2)
- H2S: Não detectável
- OD Saturação: > 80%

## Interpretação dos Indicadores

### Status dos KPIs

#### pH
- ✅ **Normal**: 6.0 ≤ pH ≤ 9.0
- ⚠️ **Anormal**: pH < 6.0 ou pH > 9.0

#### OD Saturação
- ✅ **Ideal**: OD_SAT ≥ 80%
- ⚠️ **Baixo**: OD_SAT < 80%

#### H2S
- ✅ **OK**: H2S = 0 (não detectável)
- ⚠️ **Detectável**: H2S > 0 (preocupante)

## Performance e Cache

O dashboard utiliza cache do Streamlit para otimizar performance:

- **Cache de Conexão**: Mantém conexão com banco ativa
- **Cache de Dados**: TTL de 5 minutos (300 segundos)
- **Recarregar**: Use o botão "Atualizar Dados" para forçar recarga

## Personalizações Possíveis

### Modificar Cores

Edite o arquivo `streamlit_app/app.py` na seção de CSS customizado:

```python
st.markdown("""
    <style>
    .main-header {
        color: #1E88E5;  # Altere esta cor
    }
    </style>
    """, unsafe_allow_html=True)
```

### Adicionar Novos Gráficos

Use as bibliotecas disponíveis:
- **Plotly Express**: `px.scatter()`, `px.line()`, etc.
- **Plotly Graph Objects**: `go.Figure()`
- **Altair**: Para gráficos declarativos

### Adicionar Novas Métricas

Crie uma nova função seguindo o padrão:

```python
def show_my_metric(df):
    st.subheader("Minha Métrica")
    # Seu código aqui
    st.plotly_chart(fig, use_container_width=True)
```

## Solução de Problemas

### Dashboard não abre

1. Verifique se o ambiente Poetry está ativo:
   ```bash
   poetry shell
   ```

2. Confirme que Streamlit está instalado:
   ```bash
   poetry show streamlit
   ```

3. Tente executar diretamente:
   ```bash
   poetry run streamlit run streamlit_app/app.py
   ```

### Erro de Conexão com Banco

1. Verifique credenciais em `config/database.py`
2. Teste conexão com:
   ```bash
   make test-db
   ```

3. Verifique firewall e acesso à rede

### Performance Lenta

1. Reduza o limite de registros na sidebar
2. Limpe o cache com botão "Atualizar Dados"
3. Feche outras abas do dashboard

### Gráficos não Aparecem

1. Verifique console do navegador (F12)
2. Atualize a página (Ctrl+R ou Cmd+R)
3. Limpe cache do navegador

## Desenvolvimento e Extensões

### Estrutura do Código

```
streamlit_app/
├── __init__.py
└── app.py          # Aplicação principal
```

### Adicionar Nova Aba

1. Crie uma nova função `show_my_tab(df)`
2. Adicione à lista de tabs:
   ```python
   tab7 = st.tabs(["...", "Minha Tab"])
   with tab7:
       show_my_tab(df)
   ```

### Conectar a Modelo de ML

```python
import joblib

@st.cache_resource
def load_model():
    return joblib.load('models/my_model.pkl')

model = load_model()
predictions = model.predict(df[features])
```

## Melhores Práticas

1. **Use Cache**: Sempre que possível, use `@st.cache_data` ou `@st.cache_resource`
2. **Limite Dados**: Para datasets grandes, implemente paginação
3. **Validação**: Sempre valide se `df` não é None ou vazio
4. **Feedback Visual**: Use spinners e mensagens de status
5. **Responsividade**: Use `use_container_width=True` em gráficos

## Recursos Adicionais

- [Documentação Streamlit](https://docs.streamlit.io/)
- [Plotly Python](https://plotly.com/python/)
- [Streamlit Gallery](https://streamlit.io/gallery)
- [Streamlit Components](https://streamlit.io/components)

## Próximas Implementações

Sugestões para expandir o dashboard:

- [ ] Predições de ML em tempo real
- [ ] Alertas automáticos para valores anormais
- [ ] Exportação de relatórios em PDF
- [ ] Autenticação de usuários
- [ ] Comparação histórica (semana/mês)
- [ ] Mapas geográficos dos pontos de coleta
- [ ] Integração com APIs externas
- [ ] Notificações por email/SMS

---

**Última atualização**: 2025-10-24
**Versão**: 0.1.0
