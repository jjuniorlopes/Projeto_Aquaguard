# src/llm_fallback.py
"""
Sistema de LLM com Fallback Automático

Este módulo fornece uma camada de abstração para LLMs com fallback automático:
- Gemini (Google) - LLM primário (requer API key)
- Llama (Ollama) - LLM local de backup (sem custos, sem internet)

O sistema tenta usar Gemini primeiro e automaticamente faz fallback para Llama local
se houver problemas (quota, conexão, etc.)
"""

import os
import streamlit as st
from typing import Optional, Tuple, Dict, Any
from enum import Enum


class LLMProvider(Enum):
    """Provedores de LLM disponíveis"""
    GEMINI = "gemini"
    OLLAMA = "ollama"
    AUTO = "auto"  # Fallback automático


class LLMFallbackManager:
    """
    Gerenciador de LLM com fallback automático.

    Tenta usar LLMs na seguinte ordem:
    1. Google Gemini (se API key disponível)
    2. Ollama local (se servidor rodando)
    """

    def __init__(self):
        self.preferred_provider = self._get_preferred_provider()
        self.gemini_available = self._check_gemini_available()
        self.ollama_available = self._check_ollama_available()

    def _get_preferred_provider(self) -> LLMProvider:
        """Obtém provedor preferido das configurações"""
        provider = st.secrets.get("LLM_PROVIDER", "auto")
        try:
            return LLMProvider(provider.lower())
        except ValueError:
            return LLMProvider.AUTO

    def _check_gemini_available(self) -> bool:
        """Verifica se Gemini está disponível"""
        api_key = st.secrets.get("GOOGLE_API_KEY")
        return api_key is not None and api_key != ""

    def _check_ollama_available(self) -> bool:
        """Verifica se Ollama está rodando"""
        try:
            import requests
            response = requests.get("http://localhost:11434/api/tags", timeout=2)
            return response.status_code == 200
        except Exception:
            return False

    def get_chat_llm(self, temperature: float = 0.1, verbose: bool = True) -> Tuple[Any, LLMProvider]:
        """
        Retorna LLM para chat com fallback automático.

        Args:
            temperature: Temperatura do modelo (0-1)
            verbose: Se deve exibir logs

        Returns:
            Tuple[LLM, Provider] - Instância do LLM e provedor usado
        """
        # Tentar Gemini primeiro (se preferido ou auto)
        if self.preferred_provider in [LLMProvider.GEMINI, LLMProvider.AUTO]:
            if self.gemini_available:
                try:
                    llm = self._get_gemini_llm(temperature, verbose)
                    if verbose:
                        st.sidebar.success("✅ Usando Google Gemini")
                    return llm, LLMProvider.GEMINI
                except Exception as e:
                    if verbose:
                        st.sidebar.warning(f"⚠️ Gemini falhou: {str(e)[:100]}")

        # Fallback para Ollama
        if self.preferred_provider in [LLMProvider.OLLAMA, LLMProvider.AUTO]:
            if self.ollama_available:
                try:
                    llm = self._get_ollama_llm(temperature, verbose)
                    if verbose:
                        st.sidebar.info("🦙 Usando Llama local (Ollama)")
                    return llm, LLMProvider.OLLAMA
                except Exception as e:
                    if verbose:
                        st.sidebar.error(f"❌ Ollama falhou: {str(e)[:100]}")

        # Nenhum LLM disponível
        error_msg = self._get_error_message()
        st.error(error_msg)
        raise RuntimeError(error_msg)

    def _get_gemini_llm(self, temperature: float, verbose: bool):
        """Cria instância do Gemini"""
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model="gemini-2.5-flash-lite",
            temperature=temperature,
            verbose=verbose,
            google_api_key=st.secrets.get("GOOGLE_API_KEY")
        )

    def _get_ollama_llm(self, temperature: float, verbose: bool):
        """Cria instância do Ollama"""
        from langchain_community.llms import Ollama

        # Modelo padrão - pode ser configurado
        model = st.secrets.get("OLLAMA_MODEL", "llama3.2:3b")

        return Ollama(
            model=model,
            temperature=temperature,
            verbose=verbose,
            base_url="http://localhost:11434"
        )

    def get_embeddings(self) -> Tuple[Any, LLMProvider]:
        """
        Retorna modelo de embeddings com fallback.

        Returns:
            Tuple[Embeddings, Provider] - Instância de embeddings e provedor usado
        """
        # Tentar Gemini primeiro
        if self.preferred_provider in [LLMProvider.GEMINI, LLMProvider.AUTO]:
            if self.gemini_available:
                try:
                    embeddings = self._get_gemini_embeddings()
                    st.sidebar.success("✅ Embeddings: Google Gemini")
                    return embeddings, LLMProvider.GEMINI
                except Exception as e:
                    st.sidebar.warning(f"⚠️ Gemini embeddings falhou: {str(e)[:100]}")

        # Fallback para embeddings locais (HuggingFace)
        try:
            embeddings = self._get_local_embeddings()
            st.sidebar.info("🤗 Embeddings: HuggingFace local")
            return embeddings, LLMProvider.OLLAMA
        except Exception as e:
            st.sidebar.error(f"❌ Embeddings locais falharam: {str(e)[:100]}")
            raise

    def _get_gemini_embeddings(self):
        """Cria instância de embeddings do Gemini"""
        from langchain_google_genai import GoogleGenerativeAIEmbeddings

        return GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=st.secrets.get("GOOGLE_API_KEY"),
            transport="grpc"
        )

    def _get_local_embeddings(self):
        """Cria instância de embeddings locais"""
        from langchain_huggingface import HuggingFaceEmbeddings

        # Modelo leve e eficiente
        model_name = st.secrets.get(
            "EMBEDDINGS_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2"
        )

        return HuggingFaceEmbeddings(
            model_name=model_name,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )

    def _get_error_message(self) -> str:
        """Gera mensagem de erro útil"""
        messages = ["❌ Nenhum LLM disponível!"]

        if not self.gemini_available:
            messages.append("\n**Gemini:** API key não configurada")
            messages.append("→ Configure GOOGLE_API_KEY em .streamlit/secrets.toml")

        if not self.ollama_available:
            messages.append("\n**Ollama:** Servidor não está rodando")
            messages.append("→ Instale: `brew install ollama` (Mac) ou visite https://ollama.ai")
            messages.append("→ Rode: `ollama serve`")
            messages.append("→ Baixe modelo: `ollama pull llama3.2:3b`")

        return "\n".join(messages)

    def get_status(self) -> Dict[str, Any]:
        """Retorna status de todos os provedores"""
        return {
            "preferred_provider": self.preferred_provider.value,
            "gemini": {
                "available": self.gemini_available,
                "status": "✅ Disponível" if self.gemini_available else "❌ Indisponível"
            },
            "ollama": {
                "available": self.ollama_available,
                "status": "✅ Disponível" if self.ollama_available else "❌ Indisponível"
            }
        }

    def display_status(self):
        """Exibe status dos LLMs na sidebar"""
        with st.sidebar.expander("🤖 Status dos LLMs", expanded=False):
            st.markdown(f"**Provedor Preferido:** {self.preferred_provider.value}")
            st.markdown("---")

            st.markdown("**Google Gemini:**")
            if self.gemini_available:
                st.success("✅ Disponível (API key configurada)")
            else:
                st.error("❌ Indisponível (sem API key)")

            st.markdown("**Ollama (Local):**")
            if self.ollama_available:
                st.success("✅ Disponível (servidor rodando)")
                try:
                    import requests
                    response = requests.get("http://localhost:11434/api/tags", timeout=2)
                    if response.status_code == 200:
                        models = response.json().get("models", [])
                        if models:
                            st.info(f"Modelos instalados: {len(models)}")
                            for model in models[:3]:  # Mostrar até 3
                                st.caption(f"• {model['name']}")
                except Exception:
                    pass
            else:
                st.error("❌ Indisponível (servidor não rodando)")
                with st.expander("💡 Como instalar Ollama"):
                    st.markdown("""
                    **MacOS:**
                    ```bash
                    brew install ollama
                    ollama serve
                    ollama pull llama3.2:3b
                    ```

                    **Linux:**
                    ```bash
                    curl -fsSL https://ollama.ai/install.sh | sh
                    ollama serve
                    ollama pull llama3.2:3b
                    ```

                    **Windows:**
                    Baixe de https://ollama.ai
                    """)


# Instância global (singleton)
_manager_instance = None


def get_llm_manager() -> LLMFallbackManager:
    """Retorna instância singleton do manager"""
    global _manager_instance
    if _manager_instance is None:
        _manager_instance = LLMFallbackManager()
    return _manager_instance
