# pages/ml_analysis_page.py
# Página de análise com Machine Learning

import streamlit as st
import pandas as pd
from pathlib import Path

from src.database_llm import load_data_from_mysql
from src.ml_models import (
    train_and_evaluate_regressor,
    train_and_evaluate_classifier,
    make_regression_prediction,
    make_classification_prediction
)
from src.utils import (
    plot_histograms,
    plot_boxplots,
    plot_correlation_heatmap,
    plot_time_series,
    preprocess_data,
    create_engineering_features
)


@st.cache_data(ttl=86400)
def get_sensor_data():
    """Carrega dados dos sensores"""
    table_name = st.secrets.get("TABLE_SENSORES", "sensores_leituras")
    return load_data_from_mysql(table_name)


@st.cache_data(ttl=3600)
def get_processed_data(df):
    """Processa e aplica engenharia de features"""
    df_processed = preprocess_data(df.copy())
    df_engineered = create_engineering_features(df_processed.copy())
    return df_engineered


def render():
    """Renderiza a página de ML"""

    st.markdown('<h1 class="main-header">🤖 Análise Preditiva (Machine Learning)</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Modelos preditivos para H2S, saúde humana e vida aquática</p>', unsafe_allow_html=True)
    st.markdown("---")

    # Carregar dados
    with st.spinner('Carregando dados...'):
        df_sensores = get_sensor_data()

    if df_sensores.empty:
        st.error("❌ Não foi possível carregar os dados do MySQL.")
        return

    # Processar dados
    with st.spinner('Processando dados e aplicando engenharia de features...'):
        df_final = get_processed_data(df_sensores)

    st.success(f"✅ {len(df_final):,} registros processados!")

    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Dados & EDA",
        "🔮 Previsão H2S",
        "❤️ Previsão PAS",
        "⚠️ Classificação Risco"
    ])

    with tab1:
        render_eda_tab(df_sensores, df_final)

    with tab2:
        render_h2s_prediction_tab(df_final)

    with tab3:
        render_pas_prediction_tab(df_final)

    with tab4:
        render_risk_classification_tab(df_final)


def render_eda_tab(df_raw, df_processed):
    """Renderiza tab de EDA"""
    st.subheader("📋 Visão Geral dos Dados")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Dados Brutos (primeiras 5 linhas):**")
        st.dataframe(df_raw.head())

    with col2:
        st.markdown("**Dados Processados (primeiras 5 linhas):**")
        st.dataframe(df_processed.head())

    st.markdown("---")
    st.subheader("🔍 Análise Exploratória")

    eda_cols = ['TEMPERATURA', 'PH', 'H2S', 'VEL_VENTO', 'PAS', 'PAD', 'OD_SAT', 'OD_MGL']

    col1, col2 = st.columns(2)

    with col1:
        plot_histograms(df_processed, eda_cols, "Distribuição das Variáveis")

    with col2:
        plot_boxplots(df_processed, eda_cols, "Detecção de Outliers")

    plot_correlation_heatmap(df_processed, eda_cols, "Correlações entre Variáveis")


def render_h2s_prediction_tab(df):
    """Renderiza tab de previsão de H2S"""
    st.subheader("🔮 Previsão da Concentração de H2S")

    st.info("**Objetivo:** Prever H2S para identificar cenários tóxicos à vida aquática")

    features = ['TEMPERATURA', 'PH', 'OD_MGL', 'VEL_VENTO', 'H2S_OD_Ratio', 'Temp_H2S_Interaction']

    with st.spinner('Treinando modelo...'):
        model, metrics, predictions_df, scaler = train_and_evaluate_regressor(df, 'H2S', features)

    if model:
        # Métricas principais
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("R² Score", f"{metrics['R2']:.4f}",
                     help="Coeficiente de determinação (0-1). Quanto mais próximo de 1, melhor o ajuste.")
        with col2:
            st.metric("RMSE", f"{metrics['RMSE']:.4f}",
                     help="Raiz do erro quadrático médio. Menor é melhor.")
        with col3:
            st.metric("MSE", f"{metrics['MSE']:.4f}",
                     help="Erro quadrático médio. Menor é melhor.")
        with col4:
            st.metric("MAE", f"{metrics['MAE']:.4f}",
                     help="Erro absoluto médio. Menor é melhor.")

        # Interpretação do R²
        r2_value = metrics['R2']
        if r2_value >= 0.9:
            st.success(f"✅ **Excelente ajuste!** O modelo explica {r2_value*100:.1f}% da variação em H2S.")
        elif r2_value >= 0.7:
            st.info(f"📊 **Bom ajuste.** O modelo explica {r2_value*100:.1f}% da variação em H2S.")
        elif r2_value >= 0.5:
            st.warning(f"⚠️ **Ajuste moderado.** O modelo explica {r2_value*100:.1f}% da variação em H2S.")
        else:
            st.error(f"❌ **Ajuste fraco.** O modelo explica apenas {r2_value*100:.1f}% da variação em H2S.")

        # Visualizações
        st.markdown("---")
        st.subheader("📊 Análise de Desempenho do Modelo")

        col1, col2 = st.columns(2)

        with col1:
            # Gráfico Real vs Previsto
            import plotly.graph_objects as go

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=predictions_df['Real'],
                y=predictions_df['Previsto'],
                mode='markers',
                name='Previsões',
                marker=dict(size=8, opacity=0.6, color='blue')
            ))

            # Linha de referência perfeita (y=x)
            min_val = min(predictions_df['Real'].min(), predictions_df['Previsto'].min())
            max_val = max(predictions_df['Real'].max(), predictions_df['Previsto'].max())
            fig.add_trace(go.Scatter(
                x=[min_val, max_val],
                y=[min_val, max_val],
                mode='lines',
                name='Previsão Perfeita',
                line=dict(color='red', dash='dash')
            ))

            fig.update_layout(
                title=f"Real vs Previsto (R² = {r2_value:.4f})",
                xaxis_title="H2S Real (ppm)",
                yaxis_title="H2S Previsto (ppm)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Gráfico de Resíduos
            residuos = predictions_df['Real'] - predictions_df['Previsto']

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=predictions_df['Previsto'],
                y=residuos,
                mode='markers',
                marker=dict(size=8, opacity=0.6, color='green')
            ))

            # Linha zero
            fig.add_hline(y=0, line_dash="dash", line_color="red")

            fig.update_layout(
                title="Análise de Resíduos",
                xaxis_title="H2S Previsto (ppm)",
                yaxis_title="Resíduo (Real - Previsto)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

        # Tabela de previsões
        st.markdown("---")
        st.subheader("📋 Amostra de Previsões")
        st.dataframe(predictions_df.head(10))

        # Simulador
        st.markdown("---")
        st.subheader("🎯 Simulador de Previsão")

        col1, col2 = st.columns(2)

        with col1:
            temp = st.slider("Temperatura (°C)", float(df['TEMPERATURA'].min()), float(df['TEMPERATURA'].max()), float(df['TEMPERATURA'].median()), 0.1)
            ph = st.slider("pH", float(df['PH'].min()), float(df['PH'].max()), float(df['PH'].median()), 0.1)
            od = st.slider("OD (mg/L)", float(df['OD_MGL'].min()), float(df['OD_MGL'].max()), float(df['OD_MGL'].median()), 0.1)

        with col2:
            vento = st.slider("Vento (m/s)", float(df['VEL_VENTO'].min()), float(df['VEL_VENTO'].max()), float(df['VEL_VENTO'].median()), 0.1)

            h2s_avg = df['H2S'].mean()
            ratio = h2s_avg / od if od != 0 else df['H2S_OD_Ratio'].median()
            interaction = temp * h2s_avg

        sim_data = {
            'TEMPERATURA': temp,
            'PH': ph,
            'OD_MGL': od,
            'VEL_VENTO': vento,
            'H2S_OD_Ratio': ratio,
            'Temp_H2S_Interaction': interaction
        }

        predicted = make_regression_prediction(model, scaler, sim_data, features)
        st.metric("H2S Previsto", f"{predicted:.2f} ppm", delta="Atenção" if predicted > 0.5 else "Normal")


def render_pas_prediction_tab(df):
    """Renderiza tab de previsão de PAS"""
    st.subheader("❤️ Previsão da Pressão Arterial Sistólica (PAS)")

    st.info("**Objetivo:** Prever impactos na saúde humana por exposição ambiental")

    features = ['H2S', 'TEMPERATURA', 'PH', 'OD_MGL', 'VEL_VENTO', 'PAD', 'H2S_OD_Ratio', 'Temp_H2S_Interaction']

    with st.spinner('Treinando modelo...'):
        model, metrics, predictions_df, scaler = train_and_evaluate_regressor(df, 'PAS', features)

    if model:
        # Métricas principais
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("R² Score", f"{metrics['R2']:.4f}",
                     help="Coeficiente de determinação (0-1). Quanto mais próximo de 1, melhor o ajuste.")
        with col2:
            st.metric("RMSE", f"{metrics['RMSE']:.4f} mmHg",
                     help="Raiz do erro quadrático médio. Menor é melhor.")
        with col3:
            st.metric("MSE", f"{metrics['MSE']:.4f}",
                     help="Erro quadrático médio. Menor é melhor.")
        with col4:
            st.metric("MAE", f"{metrics['MAE']:.4f} mmHg",
                     help="Erro absoluto médio. Menor é melhor.")

        # Interpretação do R²
        r2_value = metrics['R2']
        if r2_value >= 0.9:
            st.success(f"✅ **Excelente ajuste!** O modelo explica {r2_value*100:.1f}% da variação em PAS.")
        elif r2_value >= 0.7:
            st.info(f"📊 **Bom ajuste.** O modelo explica {r2_value*100:.1f}% da variação em PAS.")
        elif r2_value >= 0.5:
            st.warning(f"⚠️ **Ajuste moderado.** O modelo explica {r2_value*100:.1f}% da variação em PAS.")
        else:
            st.error(f"❌ **Ajuste fraco.** O modelo explica apenas {r2_value*100:.1f}% da variação em PAS.")

        # Visualizações
        st.markdown("---")
        st.subheader("📊 Análise de Desempenho do Modelo")

        col1, col2 = st.columns(2)

        with col1:
            # Gráfico Real vs Previsto
            import plotly.graph_objects as go

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=predictions_df['Real'],
                y=predictions_df['Previsto'],
                mode='markers',
                name='Previsões',
                marker=dict(size=8, opacity=0.6, color='red')
            ))

            # Linha de referência perfeita (y=x)
            min_val = min(predictions_df['Real'].min(), predictions_df['Previsto'].min())
            max_val = max(predictions_df['Real'].max(), predictions_df['Previsto'].max())
            fig.add_trace(go.Scatter(
                x=[min_val, max_val],
                y=[min_val, max_val],
                mode='lines',
                name='Previsão Perfeita',
                line=dict(color='gray', dash='dash')
            ))

            fig.update_layout(
                title=f"Real vs Previsto (R² = {r2_value:.4f})",
                xaxis_title="PAS Real (mmHg)",
                yaxis_title="PAS Previsto (mmHg)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            # Gráfico de Resíduos
            residuos = predictions_df['Real'] - predictions_df['Previsto']

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=predictions_df['Previsto'],
                y=residuos,
                mode='markers',
                marker=dict(size=8, opacity=0.6, color='orange')
            ))

            # Linha zero
            fig.add_hline(y=0, line_dash="dash", line_color="red")

            fig.update_layout(
                title="Análise de Resíduos",
                xaxis_title="PAS Previsto (mmHg)",
                yaxis_title="Resíduo (Real - Previsto)",
                height=400
            )
            st.plotly_chart(fig, use_container_width=True)

        # Tabela de previsões
        st.markdown("---")
        st.subheader("📋 Amostra de Previsões")
        st.dataframe(predictions_df.head(10))


def render_risk_classification_tab(df):
    """Renderiza tab de classificação de risco"""
    st.subheader("⚠️ Classificação de Risco de H2S")

    st.info("**Objetivo:** Classificar risco para vida aquática (Baixo/Moderado/Alto)")

    features = ['TEMPERATURA', 'PH', 'OD_MGL', 'VEL_VENTO', 'H2S_OD_Ratio', 'Temp_H2S_Interaction']
    categories = ['Baixo', 'Moderado', 'Alto']

    with st.spinner('Treinando modelo...'):
        model, metrics, predictions_df, scaler = train_and_evaluate_classifier(df, 'H2S_RISK', features, categories)

    if model:
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Acurácia", f"{metrics['Accuracy']:.4f}")
        with col2:
            st.metric("F1-Score", f"{metrics['F1-Score (weighted)']:.4f}")

        st.dataframe(predictions_df.head())
