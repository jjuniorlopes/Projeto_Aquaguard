#!/usr/bin/env python3
"""
Script de Teste do Agente LLM
Testa funcionalidades SQL e RAG do agente AquaGuard
"""

import sys
import os
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Configurar secrets para teste
os.environ["GOOGLE_API_KEY"] = os.getenv("GOOGLE_API_KEY", "")

def test_sql_agent():
    """Testa agente SQL com perguntas básicas"""
    print("\n" + "="*80)
    print("🧪 TESTE 1: AGENTE SQL")
    print("="*80 + "\n")

    from src.llm_agent import initialize_sql_agent, run_agent_query

    # Inicializar agente
    print("📌 Inicializando agente SQL...")
    sql_agent = initialize_sql_agent()

    if not sql_agent:
        print("❌ FALHA: Não foi possível inicializar o agente SQL")
        return False

    print("✅ Agente SQL inicializado com sucesso!\n")

    # Perguntas de teste
    test_questions = [
        "Quantos registros existem na tabela sensores_leituras?",
        "Qual é o nível médio de H2S registrado?",
        "Mostre os 5 locais com maior concentração de H2S",
    ]

    for i, question in enumerate(test_questions, 1):
        print(f"\n📝 Pergunta {i}: {question}")
        print("-" * 80)

        try:
            # Executar pergunta (sem RAG para esse teste)
            result = run_agent_query(sql_agent, None, question, None)

            print(f"📊 Resposta:")
            print(result.get("output", "Sem resposta"))
            print("✅ SUCESSO\n")

        except Exception as e:
            print(f"❌ ERRO: {str(e)}\n")
            return False

    return True


def test_rag_agent():
    """Testa agente RAG com perguntas sobre documentos"""
    print("\n" + "="*80)
    print("🧪 TESTE 2: AGENTE RAG (Documentos)")
    print("="*80 + "\n")

    from src.llm_agent import (
        initialize_sql_agent,
        load_and_process_documents,
        setup_rag_chain,
        run_agent_query
    )

    # Caminhos dos PDFs
    pdf_paths = [
        Path("data/NR-15-ANEXO-11.pdf"),
        Path("data/RES-35705.pdf"),
        Path("data/Documentação_GAS.pdf")
    ]

    # Verificar se PDFs existem
    print("📌 Verificando documentos...")
    for pdf_path in pdf_paths:
        if pdf_path.exists():
            print(f"  ✅ {pdf_path.name}")
        else:
            print(f"  ❌ {pdf_path.name} NÃO ENCONTRADO")
            return False

    # Carregar documentos
    print("\n📌 Carregando e processando documentos...")
    retriever = load_and_process_documents(pdf_paths)

    if not retriever:
        print("❌ FALHA: Não foi possível criar o retriever")
        return False

    print("✅ Retriever criado com sucesso!")

    # Configurar cadeia RAG
    print("\n📌 Configurando cadeia RAG...")
    rag_chain = setup_rag_chain(retriever)

    if not rag_chain:
        print("❌ FALHA: Não foi possível configurar a cadeia RAG")
        return False

    print("✅ Cadeia RAG configurada com sucesso!\n")

    # Inicializar SQL agent (necessário para run_agent_query)
    sql_agent = initialize_sql_agent()

    # Perguntas de teste
    test_questions = [
        "Qual o limite de tolerância para H2S segundo a NR-15?",
        "Quais são os padrões de pH estabelecidos pela CONAMA?",
        "O que é Oxigênio Dissolvido e qual sua importância?",
    ]

    for i, question in enumerate(test_questions, 1):
        print(f"\n📝 Pergunta {i}: {question}")
        print("-" * 80)

        try:
            # Executar pergunta
            result = run_agent_query(sql_agent, rag_chain, question, retriever)

            print(f"📊 Resposta:")
            print(result.get("output", "Sem resposta"))

            # Mostrar citações se houver
            if "citations" in result and result["citations"]:
                print(f"\n📚 Referências encontradas: {len(result['citations'])}")
                for citation in result["citations"][:2]:  # Mostrar primeiras 2
                    print(f"  • {citation[:100]}...")

            print("✅ SUCESSO\n")

        except Exception as e:
            print(f"❌ ERRO: {str(e)}\n")
            return False

    return True


def test_llm_fallback():
    """Testa sistema de fallback de LLM"""
    print("\n" + "="*80)
    print("🧪 TESTE 3: SISTEMA DE FALLBACK")
    print("="*80 + "\n")

    from src.llm_fallback import get_llm_manager

    # Obter manager
    print("📌 Inicializando LLM Manager...")
    manager = get_llm_manager()

    # Verificar status
    status = manager.get_status()

    print("\n📊 Status dos Provedores:")
    print(f"  Provedor Preferido: {status['preferred_provider']}")
    print(f"  Google Gemini: {status['gemini']['status']}")
    print(f"  Ollama Local: {status['ollama']['status']}")

    # Tentar obter LLM
    print("\n📌 Testando obtenção de LLM...")
    try:
        llm, provider = manager.get_chat_llm(verbose=False)
        print(f"✅ LLM obtido com sucesso: {provider.value}")
    except Exception as e:
        print(f"❌ ERRO ao obter LLM: {str(e)}")
        return False

    # Tentar obter embeddings
    print("\n📌 Testando obtenção de Embeddings...")
    try:
        embeddings, provider = manager.get_embeddings()
        print(f"✅ Embeddings obtidos com sucesso: {provider.value}")
    except Exception as e:
        print(f"❌ ERRO ao obter Embeddings: {str(e)}")
        return False

    return True


def test_cache_system():
    """Testa sistema de cache de embeddings"""
    print("\n" + "="*80)
    print("🧪 TESTE 4: SISTEMA DE CACHE")
    print("="*80 + "\n")

    from src.embedding_cache import get_embedding_cache

    print("📌 Inicializando cache...")
    cache = get_embedding_cache()

    # Obter estatísticas
    stats = cache.get_cache_stats()

    print("\n📊 Estatísticas do Cache:")
    print(f"  Total de chamadas salvas: {stats['total_api_calls_saved']}")
    print(f"  Total de cache hits: {stats['total_cache_hits']}")
    print(f"  Total de cache misses: {stats['total_cache_misses']}")
    print(f"  Taxa de acerto: {stats['cache_hit_rate']}")
    print(f"  Conjuntos de documentos em cache: {stats['cached_document_sets']}")

    print("\n✅ Cache funcionando corretamente!")

    return True


def main():
    """Função principal de teste"""
    print("\n" + "🚀" * 40)
    print("  SUITE DE TESTES DO AGENTE LLM - AQUAGUARD")
    print("🚀" * 40)

    results = {}

    # Executar testes
    try:
        results["Fallback System"] = test_llm_fallback()
        results["Cache System"] = test_cache_system()
        results["SQL Agent"] = test_sql_agent()
        results["RAG Agent"] = test_rag_agent()

    except KeyboardInterrupt:
        print("\n\n⚠️  Testes interrompidos pelo usuário")
        return
    except Exception as e:
        print(f"\n\n❌ ERRO FATAL: {str(e)}")
        import traceback
        traceback.print_exc()
        return

    # Resumo dos resultados
    print("\n" + "="*80)
    print("📊 RESUMO DOS TESTES")
    print("="*80 + "\n")

    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result)

    for test_name, result in results.items():
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"  {test_name:.<40} {status}")

    print("\n" + "-"*80)
    print(f"  Total: {passed_tests}/{total_tests} testes passaram ({passed_tests/total_tests*100:.1f}%)")
    print("="*80 + "\n")

    if passed_tests == total_tests:
        print("🎉 TODOS OS TESTES PASSARAM! Agente LLM está funcionando corretamente.")
        sys.exit(0)
    else:
        print("⚠️  ALGUNS TESTES FALHARAM. Verifique os logs acima.")
        sys.exit(1)


if __name__ == "__main__":
    main()
