# pages/about_page.py
# Página Sobre o projeto

import streamlit as st
from datetime import datetime


def render():
    """Renderiza a página Sobre"""

    st.markdown('<h1 class="main-header">ℹ️ Sobre o AquaGuard</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Sistema Integrado de Monitoramento de Qualidade da Água</p>', unsafe_allow_html=True)
    st.markdown("---")

    # Informações do Projeto
    st.subheader("🌊 Visão Geral do Projeto")

    st.markdown("""
    O **AquaGuard** é um sistema completo de monitoramento e análise preditiva da qualidade da água,
    com foco especial em **Sulfeto de Hidrogênio (H₂S)** e seus impactos na vida aquática e saúde humana.

    ### 🎯 Objetivos

    1. **Monitoramento em Tempo Real**
       - Coleta de dados de múltiplos sensores ambientais
       - Armazenamento estruturado em banco de dados MySQL

    2. **Análise Preditiva (Machine Learning)**
       - Previsão de concentrações de H₂S
       - Previsão de impactos na saúde humana (PAS/PAD)
       - Classificação de riscos para vida aquática

    3. **Assistência Inteligente (LLM)**
       - Agente especialista em engenharia ambiental
       - Acesso a normas técnicas (NR-15, CONAMA 357)
       - Análise de dados históricos via linguagem natural

    4. **Visualização e Insights**
       - Dashboards interativos
       - Análise exploratória de dados
       - Geração de relatórios
    """)

    st.markdown("---")

    # Arquitetura
    st.subheader("🏗️ Arquitetura do Sistema")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        ### 📊 Componentes de Dados
        - **MySQL Database**: Armazenamento de leituras
        - **Sensores IoT**: pH, Temperatura, OD, H₂S, etc.
        - **Features Engineering**: Criação de variáveis derivadas
        - **Cache System**: Otimização de embeddings
        """)

    with col2:
        st.markdown("""
        ### 🤖 Componentes de IA
        - **Scikit-learn**: Modelos de ML (regressão/classificação)
        - **Google Gemini**: LLM para análise de linguagem natural
        - **LangChain**: Orquestração de agentes e RAG
        - **FAISS**: Busca vetorial para documentos
        """)

    st.markdown("---")

    # Tecnologias
    st.subheader("💻 Stack Tecnológico")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("""
        **Frontend & Visualização**
        - Streamlit
        - Plotly
        - Matplotlib/Seaborn
        - Altair
        """)

    with col2:
        st.markdown("""
        **Backend & Processamento**
        - Python 3.10+
        - Pandas / NumPy
        - Scikit-learn
        - PyMySQL
        """)

    with col3:
        st.markdown("""
        **IA & LLM**
        - Google Generative AI
        - LangChain
        - FAISS
        - Sentence Transformers
        """)

    st.markdown("---")

    # Funcionalidades
    st.subheader("⚙️ Funcionalidades Principais")

    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Dashboard",
        "🤖 Machine Learning",
        "💬 Agente LLM",
        "🔧 Sistema"
    ])

    with tab1:
        st.markdown("""
        ### Dashboard de Visualização

        - **KPIs em Tempo Real**: Temperatura, pH, OD, H₂S
        - **Séries Temporais**: Análise de tendências
        - **Correlações**: Mapas de calor e scatter plots
        - **Análise por Local**: Comparação geográfica
        - **Qualidade de Dados**: Detecção de nulos e outliers
        - **Export CSV**: Baixar dados para análise externa
        """)

    with tab2:
        st.markdown("""
        ### Análise Preditiva (ML)

        **Modelos de Regressão:**
        - Previsão de H₂S (concentração contínua)
        - Previsão de PAS (pressão arterial)
        - Métricas: R², MSE, MAE

        **Modelos de Classificação:**
        - Risco de H₂S (Baixo/Moderado/Alto)
        - Métricas: Acurácia, F1-Score

        **Features:**
        - Engenharia automática de features
        - Normalização/Escalonamento
        - Train/Test split automático
        """)

    with tab3:
        st.markdown("""
        ### Agente LLM Especialista

        **Capacidades:**
        - Consultas SQL em linguagem natural
        - RAG sobre documentos técnicos
        - Geração de insights e recomendações
        - Citações de fontes

        **Base de Conhecimento:**
        - NR-15 Anexo 11 (Insalubridade)
        - CONAMA 357 (Qualidade da Água)
        - Documentação Técnica H₂S

        **Interface:**
        - Chat interativo
        - Histórico de conversas
        - Exemplos de perguntas
        """)

    with tab4:
        st.markdown("""
        ### Recursos do Sistema

        **Cache Inteligente:**
        - Embeddings persistentes em disco
        - FAISS index caching
        - Estatísticas de cache
        - 99% redução em chamadas API

        **Otimizações:**
        - @st.cache_data para dados
        - @st.cache_resource para modelos
        - Processamento paralelo
        - Lazy loading

        **Segurança:**
        - Secrets management (Streamlit)
        - Variáveis de ambiente
        - .gitignore configurado
        """)

    st.markdown("---")

    # Configuração
    st.subheader("📋 Informações de Configuração")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("""
        ### Variáveis de Ambiente
        - `GOOGLE_API_KEY`: API do Google Gemini
        - `MYSQL_HOST`: Host do banco MySQL
        - `MYSQL_USER`: Usuário do banco
        - `MYSQL_PASSWORD`: Senha do banco
        - `TABLE_SENSORES`: Nome da tabela de sensores
        """)

    with col2:
        st.markdown("""
        ### Arquivos de Configuração
        - `.streamlit/secrets.toml`: Credenciais
        - `.streamlit/config.toml`: Config Streamlit
        - `pyproject.toml`: Dependências Python
        - `config/database.py`: Config de banco
        """)

    st.markdown("---")

    # Estatísticas
    st.subheader("📈 Estatísticas do Sistema")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Versão", "2.0.0")

    with col2:
        st.metric("Módulos", "4")

    with col3:
        st.metric("Páginas", "4")

    with col4:
        st.metric("Modelos ML", "3")

    st.markdown("---")

    # Documentação
    st.subheader("📚 Documentação")

    st.markdown("""
    **Guias Disponíveis:**

    - `README.md` - Visão geral do projeto
    - `CACHE_QUICK_START.md` - Guia rápido de cache
    - `EMBEDDING_CACHE_GUIDE.md` - Guia completo de cache
    - `CACHE_UI_INTEGRATION_EXAMPLE.md` - Integração de UI
    - `MIGRATION_SUMMARY.md` - Resumo de migração

    **Comandos Úteis:**

    ```bash
    # Rodar aplicação
    poetry run streamlit run app.py

    # Testar cache
    poetry run python test_embedding_cache.py

    # Instalar dependências
    poetry install
    ```
    """)

    st.markdown("---")

    # Roadmap
    st.subheader("🗺️ Roadmap Futuro")

    st.markdown("""
    ### Próximas Funcionalidades

    **Curto Prazo:**
    - [ ] Alertas automáticos (email/SMS)
    - [ ] Dashboard mobile-responsive
    - [ ] Export de relatórios PDF
    - [ ] Mais modelos de ML (LSTM, XGBoost)

    **Médio Prazo:**
    - [ ] API REST para integração
    - [ ] Autenticação de usuários
    - [ ] Dashboards personalizáveis
    - [ ] Integração com mais sensores

    **Longo Prazo:**
    - [ ] App mobile nativo
    - [ ] Previsões em tempo real
    - [ ] Sistema de alertas preditivos
    - [ ] Multi-tenant support
    """)

    st.markdown("---")

    # Créditos
    st.subheader("👥 Créditos")

    st.markdown("""
    **Desenvolvido por:** Equipe AquaGuard

    **Tecnologias utilizadas:**
    - Streamlit - Framework web
    - Google Gemini - LLM
    - LangChain - Orquestração de IA
    - Scikit-learn - Machine Learning
    - Plotly - Visualizações interativas

    **Agradecimentos especiais:**
    - Comunidade Streamlit
    - Google AI Developer Program
    - Comunidade Python Brasil
    """)

    st.markdown("---")

    # Footer
    st.markdown(
        f"<div style='text-align: center; color: #666;'>"
        f"Última atualização: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>"
        f"© 2025 AquaGuard - Todos os direitos reservados"
        f"</div>",
        unsafe_allow_html=True
    )
