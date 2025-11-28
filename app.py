# app.py - AquaGuard Unified Dashboard
# Aplicação Streamlit unificada combinando análise de dados, ML e LLM Agent

import sys
from pathlib import Path

# Adicionar o diretório raiz ao path
root_dir = Path(__file__).parent
sys.path.insert(0, str(root_dir))

import streamlit as st
import os

# --- CORREÇÃO CRÍTICA DO WINDOWS RUNTIME ERROR ---
import asyncio
os.environ["GRPC_ENABLE_FORK_SUPPORT"] = "false"
if sys.platform.startswith('win'):
    try:
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    except Exception:
        pass

# Configuração da página (DEVE ser a primeira chamada Streamlit)
st.set_page_config(
    page_title="AquaGuard - Sistema Integrado",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Importar páginas
from pages import (
    dashboard_page,
    ml_analysis_page,
    llm_agent_page,
    about_page,
    sanitation_ranking_page,
    correlation_analysis_page
)

# CSS Customizado Global
st.markdown("""
    <style>
    /* Global Styles */
    .main-header {
        font-size: 3rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .stMetric {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background-color: #f8f9fa;
    }
    /* Button Styling */
    .stButton>button {
        width: 100%;
        border-radius: 0.5rem;
        font-weight: 500;
    }
    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    .stTabs [data-baseweb="tab"] {
        padding: 10px 20px;
        border-radius: 4px;
    }
    </style>
""", unsafe_allow_html=True)


def render_sidebar():
    """Renderiza a sidebar com navegação e informações"""
    with st.sidebar:
        # Logo/Header
        st.markdown("""
            <div style='text-align: center; padding: 1rem 0;'>
                <h1 style='color: #1E88E5; margin: 0;'>💧 AquaGuard</h1>
                <p style='color: #666; font-size: 0.9rem; margin: 0;'>Sistema Integrado de Monitoramento</p>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Navegação
        st.markdown("### 🧭 Navegação")

        page = st.radio(
            "Selecione a página:",
            [
                "📊 Dashboard",
                "🤖 Machine Learning",
                "💬 Agente LLM",
                "🏆 Ranking Saneamento",
                "🔬 Correlação Saneamento",
                "ℹ️ Sobre"
            ],
            label_visibility="collapsed"
        )

        st.markdown("---")

        # Informações do Sistema
        with st.expander("📋 Informações do Sistema"):
            st.markdown("""
            **Versão:** 2.0.0

            **Módulos:**
            - Dashboard de visualização
            - Análise preditiva (ML)
            - Agente LLM Especialista ⭐
            - Ranking de Saneamento
            - Análise de Correlação

            **Última atualização:** 2025-11-26
            """)

        # Referências técnicas
        with st.expander("📖 Valores de Referência"):
            st.markdown("""
            **CONAMA 357/2005**

            - **pH:** 6.0 - 9.0
            - **OD:** ≥ 5 mg/L (Classe 2)
            - **H2S:** Não detectável
            - **OD Saturação:** > 80%

            **NR-15 (Anexo 11)**

            - **H2S:** Limite de tolerância
            - Exposição ocupacional
            """)

        st.markdown("---")

        # Ações rápidas
        st.markdown("### ⚙️ Ações Rápidas")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔄 Limpar Cache", use_container_width=True):
                st.cache_data.clear()
                st.cache_resource.clear()
                st.success("Cache limpo!")
                st.rerun()

        with col2:
            if st.button("📥 Exportar", use_container_width=True):
                st.info("Funcionalidade em breve")

        return page


def main():
    """Função principal da aplicação"""

    # Renderizar sidebar e obter página selecionada
    selected_page = render_sidebar()

    # Roteamento de páginas
    if selected_page == "📊 Dashboard":
        dashboard_page.render()

    elif selected_page == "🤖 Machine Learning":
        ml_analysis_page.render()

    elif selected_page == "💬 Agente LLM":
        llm_agent_page.render()

    elif selected_page == "🏆 Ranking Saneamento":
        sanitation_ranking_page.render()

    elif selected_page == "🔬 Correlação Saneamento":
        correlation_analysis_page.render()

    elif selected_page == "ℹ️ Sobre":
        about_page.render()

    # Footer Global
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666; font-size: 0.9rem;'>"
        "💧 AquaGuard - Sistema Integrado de Monitoramento de Qualidade da Água | "
        "Desenvolvido com Streamlit, Plotly e Machine Learning"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
