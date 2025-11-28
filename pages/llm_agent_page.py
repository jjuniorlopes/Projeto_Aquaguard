# pages/llm_agent_page.py
# Página do Agente LLM Especialista

import streamlit as st
from pathlib import Path

from src.llm_agent import (
    initialize_sql_agent,
    load_and_process_documents,
    setup_rag_chain,
    run_agent_query
)
from src.cache_ui import display_full_cache_dashboard
from src.llm_fallback import get_llm_manager


# Inicializar agente e RAG (cache global)
@st.cache_resource
def get_sql_agent():
    """Inicializa agente SQL"""
    return initialize_sql_agent()


@st.cache_resource
def get_rag_components():
    """Inicializa componentes RAG"""
    pdf_paths = [
        Path("data/NR-15-ANEXO-11.pdf"),
        Path("data/RES-35705.pdf"),
        Path("data/Documentação_GAS.pdf")
    ]

    retriever = load_and_process_documents(pdf_paths)
    rag_chain = setup_rag_chain(retriever)

    return retriever, rag_chain


def render():
    """Renderiza a página do Agente LLM"""

    st.markdown('<h1 class="main-header">💬 Agente LLM Especialista</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Engenheiro Ambientalista Sênior com acesso a dados e documentos técnicos</p>', unsafe_allow_html=True)
    st.markdown("---")

    # Mostrar cache dashboard
    display_full_cache_dashboard()

    # Mostrar status dos LLMs
    llm_manager = get_llm_manager()
    llm_manager.display_status()

    # Informações do Agente
    with st.expander("ℹ️ Sobre o Agente", expanded=False):
        st.markdown("""
        ### 🤖 Capacidades do Agente

        **Acesso a Dados (SQL):**
        - Consulta direta ao banco MySQL
        - Análise estatística de sensores
        - Identificação de padrões e tendências

        **Base de Conhecimento (RAG):**
        - NR-15 - Atividades e Operações Insalubres
        - CONAMA 357 - Qualidade da Água
        - Documentação Técnica sobre H2S

        **Funcionalidades:**
        - Responde perguntas sobre dados históricos
        - Fornece referências normativas
        - Gera insights e recomendações
        - Cria visualizações (JSON para gráficos)
        """)

    # Exemplos de perguntas
    with st.expander("💡 Exemplos de Perguntas"):
        st.markdown("""
        **Análise de Dados:**
        - Qual o nível médio de H2S nos últimos 7 dias?
        - Mostre um ranking dos 10 locais com maior H2S
        - Qual a correlação entre temperatura e OD?

        **Normas e Referências:**
        - Quais são os limites de pH estabelecidos pela CONAMA?
        - Qual o limite de tolerância para H2S segundo a NR-15?
        - O que é Oxigênio Dissolvido e qual sua importância?

        **Análise Integrada:**
        - Os níveis de H2S estão dentro dos padrões da CONAMA?
        - Quais locais apresentam risco para vida aquática?
        - Como a temperatura influencia a concentração de H2S?
        """)

    st.markdown("---")

    # Inicializar componentes
    with st.spinner('Inicializando agente...'):
        sql_agent = get_sql_agent()
        retriever, rag_chain = get_rag_components()

    if not sql_agent:
        st.error("❌ Erro ao inicializar agente SQL")
        return

    if not retriever or not rag_chain:
        st.warning("⚠️ RAG não disponível. Apenas consultas SQL funcionarão.")

    st.success("✅ Agente inicializado e pronto!")

    # Interface de chat
    st.subheader("💬 Converse com o Agente")

    # Histórico de chat
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Mostrar histórico
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            # Mostrar citações se houver
            if "citations" in message and message["citations"]:
                with st.expander("📚 Referências"):
                    for citation in message["citations"]:
                        st.info(citation)

    # Input do usuário
    if prompt := st.chat_input("Faça uma pergunta..."):
        # Adicionar mensagem do usuário
        st.session_state.messages.append({"role": "user", "content": prompt})

        with st.chat_message("user"):
            st.markdown(prompt)

        # Processar resposta
        with st.chat_message("assistant"):
            with st.spinner("Processando..."):
                response = run_agent_query(sql_agent, rag_chain, prompt, retriever)

            # Mostrar resposta
            st.markdown(response["output"])

            # Mostrar citações se houver
            if "citations" in response and response["citations"]:
                with st.expander("📚 Referências"):
                    for citation in response["citations"]:
                        st.info(citation)

        # Adicionar resposta do assistente ao histórico
        st.session_state.messages.append({
            "role": "assistant",
            "content": response["output"],
            "citations": response.get("citations", [])
        })

    # Botão para limpar histórico
    if st.session_state.messages:
        if st.button("🗑️ Limpar Histórico"):
            st.session_state.messages = []
            st.rerun()
