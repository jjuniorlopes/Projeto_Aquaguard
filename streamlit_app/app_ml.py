# streamlit_app/app_ml.py
# Dashboard Streamlit com Machine Learning e LLM Agent
# Migrado de projeto_aquaguard/app.py

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import json
from pathlib import Path
import os
import sys
import altair as alt  # Importar altair para gráficos interativos
import asyncio  # Necessário para a correção do RuntimeError

# --- CORREÇÃO CRÍTICA DO WINDOWS RUNTIME ERROR ---
# O erro "RuntimeError: There is no current event loop" é comum ao usar grpc.aio (usado pelo GenAI) no Streamlit no Windows.
# Esta correção força o uso da política de event loop correta.
os.environ["GRPC_ENABLE_FORK_SUPPORT"] = "false" # Tentativa de correção anterior (mantida)
if sys.platform.startswith('win'):
    try:
        # Usa WindowsSelectorEventLoopPolicy para maior compatibilidade com threads Streamlit
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        st.success("Política de event loop do asyncio para Windows aplicada com sucesso.")
    except Exception as e:
        st.warning(f"Não foi possível aplicar a política asyncio para Windows: {e}. O erro pode persistir.")
# --------------------------------------------------------------------------

# Adicionar o diretório raiz ao path para imports
root_dir = Path(__file__).parent.parent
sys.path.insert(0, str(root_dir))

# Imports dos módulos locais
from src.database_llm import load_data_from_mysql, get_table_names, get_sql_engine
from src.ml_models import train_and_evaluate_regressor, train_and_evaluate_classifier, make_regression_prediction, make_classification_prediction
from src.llm_agent import initialize_sql_agent, run_agent_query, load_and_process_documents, setup_rag_chain
from src.utils import plot_histograms, plot_boxplots, plot_correlation_heatmap, plot_time_series, preprocess_data, create_engineering_features

# --- Configurações do Streamlit ---
st.set_page_config(layout="wide", page_title="AquaGuard H₂S AI Monitor", page_icon="🌊")

# --- Variáveis Globais / Cache ---
# Nomes das tabelas do DB
TABLE_SENSORES = st.secrets.get("TABLE_SENSORES", "sensores_leituras")

# Chave da API Google Gemini
GOOGLE_API_KEY = st.secrets.get("GOOGLE_API_KEY")

# --- Inicialização do Agente LLM e RAG ---
sql_agent = initialize_sql_agent()

# Caminhos dos documentos para RAG (agora todos PDF)
pdf_paths = [
    Path("data/NR-15-ANEXO-11.pdf"),
    Path("data/RES-35705.pdf")
]
doc_gas_path = Path("data/Documentação_GAS.pdf") 

# Lista final de caminhos para a função de carregamento
all_rag_paths = pdf_paths + [doc_gas_path] 

# Carrega e processa os documentos para criar o Retriever (onde o erro ocorria)
retriever = load_and_process_documents(all_rag_paths, GOOGLE_API_KEY) 
rag_chain = setup_rag_chain(retriever, GOOGLE_API_KEY)

# --- Título e Ícones ---
st.markdown("<h1 style='text-align: center; color: #007BFF;'>🌊 AquaGuard H₂S AI Monitor 💧</h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center; color: #333333;'>Monitoramento Preditivo de H₂S em Recursos Hídricos e Impactos na Saúde Humana</h3>", unsafe_allow_html=True)

# --- Sidebar para Navegação ---
st.sidebar.title("Navegação")
page = st.sidebar.radio("Selecione uma seção:", ["Dashboard Analítico (ML)", "Agente Especialista (LLM)"])

# --- Carregamento de Dados (Cache) ---
#@st.cache_data(ttl=3600)
@st.cache_data(ttl=86400)
def get_sensor_data():
    return load_data_from_mysql(TABLE_SENSORES)

df_sensores = get_sensor_data()

if df_sensores.empty:
    st.error("Não foi possível carregar os dados de sensores do MySQL. Verifique a conexão e as credenciais.")
    st.stop()

# Realizar pré-processamento e engenharia de features uma única vez e armazenar
@st.cache_data(ttl=3600)
def get_processed_engineered_data(df):
    st.info("Iniciando pré-processamento e engenharia de features...")
    df_processed = preprocess_data(df.copy())
    df_engineered = create_engineering_features(df_processed.copy())
    st.success("Pré-processamento e engenharia de features concluídos.")
    return df_engineered

df_final = get_processed_engineered_data(df_sensores.copy())


# --- Página do Dashboard Analítico (ML) ---
if page == "Dashboard Analítico (ML)":
    st.header("📈 Dashboard Analítico (Machine Learning)")
    st.markdown("Esta seção apresenta as análises preventivas e preditivas realizadas pelos algoritmos de Machine Learning sobre os dados dos sensores. O objetivo é correlacionar as variáveis ambientais com indicadores de saúde e vida aquática.")

    st.subheader("📋 Visão Geral dos Dados Brutos")
    st.write("Aqui estão as primeiras linhas dos dados carregados do MySQL:")
    st.dataframe(df_sensores.head())
    st.write(f"Total de registros: {len(df_sensores)}")

    st.subheader("🧹 1. Coleta e Preparação de Dados")
    st.markdown("""
        **Pré-processamento e Engenharia de Features:**
        - **Limpeza:** Valores ausentes foram tratados (com mediana para numéricos, moda para categóricos) e outliers foram limitados usando o método IQR (Interquartile Range) para garantir a qualidade dos dados.
        - **Engenharia de Features:** Novas variáveis como 'H2S_OD_Ratio' (razão H2S/Oxigênio Dissolvido), 'PH_Category' (categorização do pH) e 'Temp_H2S_Interaction' foram criadas para enriquecer o conjunto de dados para os modelos de ML. Além disso, features temporais (Ano, Mês, Dia da Semana, Hora) foram extraídas da coluna 'DATA_REGISTRO'.
    """)
    st.write("Visualização dos dados após pré-processamento e engenharia de features (primeiras 5 linhas):")
    st.dataframe(df_final.head())
    st.write(f"Colunas após engenharia: {', '.join(df_final.columns.tolist())}")

    st.subheader("🔍 2. Análise Exploratória de Dados (EDA)")
    
    # Colunas numéricas para EDA
    eda_numeric_cols = ['TEMPERATURA', 'PH', 'H2S', 'VEL_VENTO', 'PAS', 'PAD', 'OD_SAT', 'OD_MGL', 'H2S_OD_Ratio', 'Temp_H2S_Interaction']
    
    col1_eda, col2_eda = st.columns(2)
    with col1_eda:
        plot_histograms(df_final, eda_numeric_cols, "Distribuição das Variáveis Ambientais e de Saúde")
    with col2_eda:
        plot_boxplots(df_final, eda_numeric_cols, "Detecção de Outliers e Distribuição (após tratamento)")
    
    st.markdown("---")
    st.subheader("Análise de Correlação")
    st.markdown("""
        O mapa de calor de correlação abaixo mostra as relações entre as variáveis numéricas.
        - **Correlação H2S vs. OD:** Espera-se uma correlação negativa forte, indicando que quando o H2S aumenta, o Oxigênio Dissolvido tende a diminuir, e vice-versa.
        - **H2S vs. Temperatura/pH:** A temperatura e o pH influenciam a solubilidade e toxicidade do H2S.
        - **H2S/OD vs. PAS/PAD:** Pode haver correlações que indiquem impactos na saúde humana.
    """)
    plot_correlation_heatmap(df_final, eda_numeric_cols, "Mapa de Calor de Correlação entre Variáveis")

    if 'DATA_REGISTRO' in df_final.columns:
        st.subheader("Tendências Temporais (H2S e Oxigênio Dissolvido)")
        col_ts1, col_ts2 = st.columns(2)
        with col_ts1:
            plot_time_series(df_final, 'DATA_REGISTRO', 'H2S', "Tendência Temporal de H2S")
        with col_ts2:
            plot_time_series(df_final, 'DATA_REGISTRO', 'OD_MGL', "Tendência Temporal de Oxigênio Dissolvido (mg/L)")
        st.markdown("As séries temporais acima permitem identificar padrões, sazonalidades ou picos nas concentrações de H2S e OD, que são cruciais para a análise preventiva.")


    st.subheader("🎯 3. Definição do Problema e Variável-Alvo & 4. Divisão dos Dados & 5. Seleção e Treinamento do Modelo & 6. Avaliação do Modelo & 7. Otimização")

    # --- Problema de Regressão 1: Prever H2S ---
    st.markdown("### Previsão da Concentração de H2S")
    st.markdown("""
        **Objetivo:** Prever a concentração de H2S (valor contínuo) em recursos hídricos.
        - **Variável-alvo (y):** `H2S`
        - **Features (X):** `TEMPERATURA`, `pH`, `OD_MGL`, `VEL_VENTO`, `H2S_OD_Ratio`, `Temp_H2S_Interaction`
    """)
    h2s_features = ['TEMPERATURA', 'PH', 'OD_MGL', 'VEL_VENTO', 'H2S_OD_Ratio', 'Temp_H2S_Interaction']
    h2s_model, h2s_metrics, h2s_predictions_df, h2s_scaler, X_h2s = train_and_evaluate_regressor(df_final, 'H2S', h2s_features) # Adicionado X_h2s

    if h2s_model:
        st.subheader("Resultados das Previsões de H2S")
        st.dataframe(h2s_predictions_df.head())
        st.markdown(f"**Conclusão H2S:** O modelo **{h2s_model.__class__.__name__}** se destacou na previsão da concentração de H2S, com um R² de **{h2s_metrics['R2']:.4f}** e MSE de **{h2s_metrics['MSE']:.4f}**. Isso indica que o modelo consegue explicar aproximadamente {h2s_metrics['R2']*100:.2f}% da variância do H2S. A capacidade de prever picos de H2S é crucial para a prevenção de cenários tóxicos na vida aquática.")

        st.subheader("Simulação de Previsão de H2S (Cenário 'E se?')")
        st.write("Use os controles abaixo para simular a previsão de H2S com diferentes condições:")
        sim_temp = st.slider("Temperatura (°C)", min_value=float(df_final['TEMPERATURA'].min()), max_value=float(df_final['TEMPERATURA'].max()), value=float(df_final['TEMPERATURA'].median()), step=0.1, key='sim_temp_h2s')
        sim_ph = st.slider("pH", min_value=float(df_final['PH'].min()), max_value=float(df_final['PH'].max()), value=float(df_final['PH'].median()), step=0.1, key='sim_ph_h2s')
        sim_od_mgl = st.slider("Oxigênio Dissolvido (mg/L)", min_value=float(df_final['OD_MGL'].min()), max_value=float(df_final['OD_MGL'].max()), value=float(df_final['OD_MGL'].median()), step=0.1, key='sim_od_mgl_h2s')
        sim_vel_vento = st.slider("Velocidade do Vento (m/s)", min_value=float(df_final['VEL_VENTO'].min()), max_value=float(df_final['VEL_VENTO'].max()), value=float(df_final['VEL_VENTO'].median()), step=0.1, key='sim_vel_vento_h2s')

        # Criar H2S_OD_Ratio e Temp_H2S_Interaction para simulação
        # Usar um valor médio razoável para H2S se for necessário para a interação,
        # já que H2S é a variável a ser prevista. Ou usar a média para a interação.
        sim_h2s_for_interaction = df_final['H2S'].mean() # Usar a média para o cálculo da feature de interação
        sim_h2s_od_ratio = sim_h2s_for_interaction / sim_od_mgl if sim_od_mgl != 0 else df_final['H2S_OD_Ratio'].median()
        sim_temp_h2s_interaction = sim_temp * sim_h2s_for_interaction 

        sim_data_h2s = {
            'TEMPERATURA': sim_temp,
            'PH': sim_ph,
            'OD_MGL': sim_od_mgl,
            'VEL_VENTO': sim_vel_vento,
            'H2S_OD_Ratio': sim_h2s_od_ratio,
            'Temp_H2S_Interaction': sim_temp_h2s_interaction
        }
        predicted_h2s = make_regression_prediction(h2s_model, h2s_scaler, sim_data_h2s, h2s_features)
        st.metric(label="H2S Previsto (ppm)", value=f"{predicted_h2s:.2f}")
        st.write(f"Esta previsão simula a concentração de H2S com os parâmetros fornecidos. Para este cenário, o H2S previsto é de **{predicted_h2s:.2f} ppm**.")
        st.markdown(f"""
            **Impacto:** Essas previsões são cruciais para a **prevenção de cenários tóxicos para a vida aquática**. Altas previsões de H2S (e baixas de OD) em um dado período podem disparar alertas para as autoridades monitorarem ou intervirem, protegendo a fauna e flora aquática.
        """)

    st.markdown("---")

    # --- Problema de Regressão 2: Prever PAS ---
    st.markdown("### Previsão da Pressão Arterial Sistólica (PAS)")
    st.markdown("""
        **Objetivo:** Prever a PAS (valor contínuo) com base em variáveis ambientais e de saúde.
        - **Variável-alvo (y):** `PAS`
        - **Features (X):** `H2S`, `TEMPERATURA`, `pH`, `OD_MGL`, `VEL_VENTO`, `PAD`, `H2S_OD_Ratio`, `Temp_H2S_Interaction`
    """)
    pas_features = ['H2S', 'TEMPERATURA', 'PH', 'OD_MGL', 'VEL_VENTO', 'PAD', 'H2S_OD_Ratio', 'Temp_H2S_Interaction']
    pas_model, pas_metrics, pas_predictions_df, pas_scaler, X_pas = train_and_evaluate_regressor(df_final, 'PAS', pas_features) # Adicionado X_pas

    if pas_model:
        st.subheader("Resultados das Previsões de PAS")
        st.dataframe(pas_predictions_df.head())
        st.markdown(f"**Conclusão PAS:** O modelo **{pas_model.__class__.__name__}** demonstrou boa capacidade de prever a PAS, com um R² de **{pas_metrics['R2']:.4f}** e MSE de **{pas_metrics['MSE']:.4f}**. A identificação de correlações entre fatores ambientais (como H2S) e indicadores de saúde (PAS) é fundamental para análises preventivas em saúde pública.")
        
        st.subheader("Simulação de Previsão de PAS (Cenário 'E se?')")
        st.write("Use os controles abaixo para simular a previsão de PAS com diferentes condições:")
        sim_h2s_pas = st.slider("H2S (ppm)", min_value=float(df_final['H2S'].min()), max_value=float(df_final['H2S'].max()), value=float(df_final['H2S'].median()), step=0.1, key='sim_h2s_pas')
        sim_temp_pas = st.slider("Temperatura (°C)", min_value=float(df_final['TEMPERATURA'].min()), max_value=float(df_final['TEMPERATURA'].max()), value=float(df_final['TEMPERATURA'].median()), step=0.1, key='sim_temp_pas')
        sim_ph_pas = st.slider("pH", min_value=float(df_final['PH'].min()), max_value=float(df_final['PH'].max()), value=float(df_final['PH'].median()), step=0.1, key='sim_ph_pas')
        sim_od_mgl_pas = st.slider("Oxigênio Dissolvido (mg/L)", min_value=float(df_final['OD_MGL'].min()), max_value=float(df_final['OD_MGL'].max()), value=float(df_final['OD_MGL'].median()), step=0.1, key='sim_od_mgl_pas')
        sim_vel_vento_pas = st.slider("Velocidade do Vento (m/s)", min_value=float(df_final['VEL_VENTO'].min()), max_value=float(df_final['VEL_VENTO'].max()), value=float(df_final['VEL_VENTO'].median()), step=0.1, key='sim_vel_vento_pas')
        sim_pad_pas = st.slider("PAD (Pressão Arterial Diastólica)", min_value=float(df_final['PAD'].min()), max_value=float(df_final['PAD'].max()), value=float(df_final['PAD'].median()), step=0.1, key='sim_pad_pas')
        
        sim_h2s_od_ratio_pas = sim_h2s_pas / sim_od_mgl_pas if sim_od_mgl_pas != 0 else df_final['H2S_OD_Ratio'].median()
        sim_temp_h2s_interaction_pas = sim_temp_pas * sim_h2s_pas

        sim_data_pas = {
            'H2S': sim_h2s_pas,
            'TEMPERATURA': sim_temp_pas,
            'PH': sim_ph_pas,
            'OD_MGL': sim_od_mgl_pas,
            'VEL_VENTO': sim_vel_vento_pas,
            'PAD': sim_pad_pas,
            'H2S_OD_Ratio': sim_h2s_od_ratio_pas,
            'Temp_H2S_Interaction': sim_temp_h2s_interaction_pas
        }
        predicted_pas = make_regression_prediction(pas_model, pas_scaler, sim_data_pas, pas_features)
        st.metric(label="PAS Prevista (mmHg)", value=f"{predicted_pas:.2f}")
        st.write(f"Para este cenário, a PAS prevista é de **{predicted_pas:.2f} mmHg**.")
        st.markdown(f"""
            **Impacto:** Isso oferece uma ferramenta de **análise preventiva em saúde pública**. Se o modelo prever que a exposição a certas condições ambientais (especialmente altos H2S) está correlacionada com aumentos na PAS, isso pode justificar recomendações para a população local, como evitar a área em certos horários ou a implementação de medidas de mitigação.
        """)

    st.markdown("---")
    
    # --- Problema de Classificação 1: Risco de H2S para Vida Aquática ---
    st.markdown("### Classificação de Risco de H2S para Vida Aquática")
    st.markdown("""
        **Objetivo:** Classificar o risco do H2S para a vida aquática em categorias ("Baixo", "Moderado", "Alto").
        - **Variável-alvo (y):** `H2S_RISK` (derivado de `H2S`)
        - **Features (X):** `TEMPERATURA`, `pH`, `OD_MGL`, `VEL_VENTO`, `H2S_OD_Ratio`, `Temp_H2S_Interaction`, `PH_Category` (como one-hot encoded)
    """)
    h2s_risk_features = ['TEMPERATURA', 'PH', 'OD_MGL', 'VEL_VENTO', 'H2S_OD_Ratio', 'Temp_H2S_Interaction']
    h2s_risk_categories = ['Baixo', 'Moderado', 'Alto'] # Definir as categorias esperadas
    h2s_risk_model, h2s_risk_metrics, h2s_risk_predictions_df, h2s_risk_scaler, X_h2s_risk = train_and_evaluate_classifier(df_final, 'H2S_RISK', h2s_risk_features, h2s_risk_categories)

    if h2s_risk_model:
        st.subheader("Resultados das Previsões de Risco de H2S")
        st.dataframe(h2s_risk_predictions_df.head())
        st.markdown(f"**Conclusão Risco H2S:** O modelo **{h2s_risk_model.__class__.__name__}** alcançou uma acurácia de **{h2s_risk_metrics['Accuracy']:.4f}** e F1-Score (weighted) de **{h2s_risk_metrics['F1-Score (weighted)']:.4f}** na classificação do risco de H2S. Isso é vital para categorizar a qualidade da água e emitir alertas sobre ambientes inóspitos.")
        
        st.subheader("Simulação de Classificação de Risco de H2S")
        st.write("Simule o risco de H2S para a vida aquática com base nas condições:")
        sim_temp_risk = st.slider("Temperatura (°C)", min_value=float(df_final['TEMPERATURA'].min()), max_value=float(df_final['TEMPERATURA'].max()), value=float(df_final['TEMPERATURA'].median()), step=0.1, key='sim_temp_risk')
        sim_ph_risk = st.slider("pH", min_value=float(df_final['PH'].min()), max_value=float(df_final['PH'].max()), value=float(df_final['PH'].median()), step=0.1, key='sim_ph_risk')
        sim_od_mgl_risk = st.slider("Oxigênio Dissolvido (mg/L)", min_value=float(df_final['OD_MGL'].min()), max_value=float(df_final['OD_MGL'].max()), value=float(df_final['OD_MGL'].median()), step=0.1, key='sim_od_mgl_risk')
        sim_vel_vento_risk = st.slider("Velocidade do Vento (m/s)", min_value=float(df_final['VEL_VENTO'].min()), max_value=float(df_final['VEL_VENTO'].max()), value=float(df_final['VEL_VENTO'].median()), step=0.1, key='sim_vel_vento_risk')
        
        # O PH_Category precisa ser tratado como one-hot encoded para a simulação
        ph_category_options = ['Ácido', 'Neutro', 'Básico']
        sim_ph_cat_risk_selected = st.selectbox("Categoria de pH", ph_category_options, key='sim_ph_cat_risk')

        # Para simulação, H2S será um valor médio ou 0, pois é a variável target
        sim_h2s_val_for_ratio = df_final['H2S'].mean() # Usar a média para o cálculo da feature de interação
        sim_h2s_od_ratio_risk = sim_h2s_val_for_ratio / sim_od_mgl_risk if sim_od_mgl_risk != 0 else df_final['H2S_OD_Ratio'].median()
        sim_temp_h2s_interaction_risk = sim_temp_risk * sim_h2s_val_for_ratio

        # Criar o dicionário de dados de simulação
        sim_data_h2s_risk = {
            'TEMPERATURA': sim_temp_risk,
            'PH': sim_ph_risk,
            'OD_MGL': sim_od_mgl_risk,
            'VEL_VENTO': sim_vel_vento_risk,
            'H2S_OD_Ratio': sim_h2s_od_ratio_risk,
            'Temp_H2S_Interaction': sim_temp_h2s_interaction_risk,
        }
        # Adicionar as colunas one-hot encoded para PH_Category
        for category in ph_category_options:
            sim_data_h2s_risk[f'PH_Category_{category}'] = 1 if category == sim_ph_cat_risk_selected else 0

        # O `make_classification_prediction` precisa receber as colunas exatas que o modelo foi treinado
        # incluindo as colunas dummy. X_h2s_risk representa essas colunas.
        predicted_risk, probabilities = make_classification_prediction(h2s_risk_model, h2s_risk_scaler, sim_data_h2s_risk, X_h2s_risk.columns.tolist()) 

        st.metric(label="Risco de H2S Previsto", value=predicted_risk)
        st.write("Probabilidades:")
        st.json(probabilities)
        st.markdown(f"""
            **Impacto na Vida Aquática:** Prever baixos níveis de OD e/ou altos níveis de H2S em determinados períodos ou locais é um **alerta claro de estresse ou mortalidade para a vida aquática**. O simulador pode ser usado para modelar cenários de poluição, prevendo como os ecossistemas aquáticos seriam afetados.
        """)
    
    st.markdown("---")

# --- Página do Agente Especialista (LLM) ---
elif page == "Agente Especialista (LLM)":
    st.header("🤖 Agente Especialista (LLM)")
    st.markdown("""
        Esta seção permite interagir com um Agente de IA especialista em engenharia ambiental, capaz de responder a perguntas sobre dados de sensores (MySQL) e documentos normativos (RAG - NR 15, CONAMA, Documentação GAS).
        O agente pode gerar análises, identificar padrões e fornecer insights valiosos.
    """)

    user_question = st.text_input("Faça uma pergunta ao Agente Especialista:", placeholder="Qual o nível médio de H2S nos últimos 7 dias? Quais são os limites de pH estabelecidos pela CONAMA?")

    if user_question:
        with st.spinner("Processando sua pergunta..."):
            # A função run_agent_query agora espera o retriever para poder extrair as citações
            response = run_agent_query(sql_agent, rag_chain, user_question, retriever) 

            st.subheader("Resposta do Agente:")
            st.markdown(response["output"])

            if "citations" in response and response["citations"]:
                st.subheader("Referências (RAG):")
                for citation in response["citations"]:
                    st.info(citation)

# Adicione esta seção ao final do app.py para garantir que a coluna `X` esteja definida
# para a simulação de classificação, caso a lógica do seu `ml_models.py` precise dela.
# Isso pode ser ajustado para ser mais específico no ml_models ou na chamada.
# Por exemplo, X_h2s_risk é retornado por train_and_evaluate_classifier.
# Para evitar NameError caso não haja um modelo ou o dataset esteja vazio,
# vamos inicializar X_h2s_risk de forma segura.
if 'X_h2s_risk' not in locals():
    X_h2s_risk = pd.DataFrame() # DataFrame vazio se não houver modelo