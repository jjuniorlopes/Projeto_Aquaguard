"""
Página do Dashboard - Análise de Correlação Saneamento × Qualidade da Água
===========================================================================

Análise da correlação entre indicadores de saneamento e leituras de sensores
de qualidade da água, demonstrando o impacto da infraestrutura sanitária.

Autor: Claude Code
Data: 2025-01-18
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path
import sys

# Adicionar diretório raiz ao path
ROOT_DIR = Path(__file__).parent.parent
sys.path.append(str(ROOT_DIR))

from src.utils import get_correlation_matrix


def load_sanitation_data():
    """Carrega dados de saneamento."""
    try:
        data_path = ROOT_DIR / "data" / "ranking_saneamento" / "processed" / "ranking_2025_features.csv"
        if data_path.exists():
            return pd.read_csv(data_path)
        return None
    except Exception as e:
        st.error(f"Erro ao carregar dados de saneamento: {e}")
        return None


def generate_synthetic_sensor_data(df_sanitation):
    """
    Gera dados sintéticos de sensores baseados em correlações esperadas com saneamento.

    Esta é uma simulação para demonstração, até que dados reais de sensores sejam integrados.

    Correlações esperadas:
    - H2S (sulfeto) aumenta com piora do ITE (esgoto)
    - OD (oxigênio) aumenta com melhora do ITE
    - pH mais estável com melhor saneamento
    """
    np.random.seed(42)

    n_samples = len(df_sanitation)

    # Simular H2S (0-5 ppm) - INVERSAMENTE proporcional ao ITE
    # Quanto pior o tratamento de esgoto, mais H2S
    h2s_base = 5 - (df_sanitation['ITE'] / 100) * 4.5  # Range: 0.5-5.0
    h2s_noise = np.random.normal(0, 0.3, n_samples)
    h2s = np.clip(h2s_base + h2s_noise, 0.1, 5.0)

    # Simular OD (0-12 mg/L) - DIRETAMENTE proporcional ao ITE
    # Melhor tratamento de esgoto = mais oxigênio na água
    od_base = 2 + (df_sanitation['ITE'] / 100) * 8  # Range: 2-10
    od_noise = np.random.normal(0, 0.8, n_samples)
    od = np.clip(od_base + od_noise, 1.0, 12.0)

    # Simular pH (6-9) - mais estável com melhor saneamento
    ph_base = 7.0 + (df_sanitation['score_saneamento'] / 100) * 0.5
    ph_noise = np.random.normal(0, 0.3, n_samples)
    ph = np.clip(ph_base + ph_noise, 6.0, 9.0)

    # Simular Turbidez (0-50 NTU) - INVERSAMENTE proporcional ao ITA
    turbidity_base = 30 - (df_sanitation['ITA'] / 100) * 25
    turbidity_noise = np.random.normal(0, 3, n_samples)
    turbidity = np.clip(turbidity_base + turbidity_noise, 1.0, 50.0)

    # Simular Temperatura (15-30°C) - menos relacionada ao saneamento
    temperature = np.random.normal(22, 3, n_samples)
    temperature = np.clip(temperature, 15, 30)

    # Criar DataFrame
    df_sensors = pd.DataFrame({
        'municipio': df_sanitation['municipio'],
        'uf': df_sanitation['uf'],
        'H2S': h2s,
        'OD': od,
        'pH': ph,
        'Turbidez': turbidity,
        'Temperatura': temperature
    })

    return df_sensors


def merge_sanitation_sensors(df_sanitation, df_sensors):
    """Merge dados de saneamento e sensores."""
    df_merged = pd.merge(
        df_sanitation,
        df_sensors,
        on=['municipio', 'uf'],
        how='inner'
    )
    return df_merged


def create_correlation_heatmap(df):
    """Cria heatmap de correlação entre saneamento e sensores."""
    # Selecionar colunas relevantes
    sanitation_cols = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR', 'score_saneamento']
    sensor_cols = ['H2S', 'OD', 'pH', 'Turbidez']

    cols_all = sanitation_cols + sensor_cols

    # Calcular matriz de correlação
    corr_matrix = df[cols_all].corr()

    # Criar heatmap
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.index,
        colorscale='RdBu',
        zmid=0,
        text=corr_matrix.values.round(2),
        texttemplate='%{text}',
        textfont={"size": 10},
        colorbar=dict(title="Correlação")
    ))

    fig.update_layout(
        title="Matriz de Correlação: Saneamento × Sensores",
        xaxis_title="",
        yaxis_title="",
        height=600,
        width=800
    )

    st.plotly_chart(fig, use_container_width=True)

    return corr_matrix


def create_scatter_analysis(df, sanitation_indicator, sensor_indicator):
    """Cria scatter plot entre indicador de saneamento e sensor."""
    fig = px.scatter(
        df,
        x=sanitation_indicator,
        y=sensor_indicator,
        color='uf',
        size='score_saneamento',
        hover_data=['municipio', 'ranking_geral'],
        trendline='ols',
        title=f'Correlação: {sanitation_indicator} vs {sensor_indicator}',
        labels={
            sanitation_indicator: f'{sanitation_indicator} (%)',
            sensor_indicator: f'{sensor_indicator}',
            'uf': 'Estado'
        },
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)

    # Calcular e exibir correlação
    correlation = df[sanitation_indicator].corr(df[sensor_indicator])

    col1, col2 = st.columns(2)
    with col1:
        st.metric("Correlação de Pearson", f"{correlation:.3f}")

    with col2:
        interpretation = "Forte" if abs(correlation) > 0.7 else \
                        "Moderada" if abs(correlation) > 0.4 else "Fraca"
        direction = "positiva" if correlation > 0 else "negativa"
        st.metric("Interpretação", f"{interpretation} {direction}")


def create_comparative_boxplot(df):
    """Cria boxplots comparativos de sensores por classificação de saneamento."""
    # Criar classificação de saneamento
    df['Saneamento'] = pd.cut(
        df['score_saneamento'],
        bins=[0, 50, 70, 85, 100],
        labels=['Ruim', 'Regular', 'Bom', 'Excelente']
    )

    sensor_cols = ['H2S', 'OD', 'pH', 'Turbidez']

    # Criar subplots
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=sensor_cols,
        vertical_spacing=0.12,
        horizontal_spacing=0.1
    )

    colors = {'Ruim': 'red', 'Regular': 'orange', 'Bom': 'lightblue', 'Excelente': 'green'}

    for i, sensor in enumerate(sensor_cols):
        row = i // 2 + 1
        col = i % 2 + 1

        for classification in ['Ruim', 'Regular', 'Bom', 'Excelente']:
            data = df[df['Saneamento'] == classification][sensor]

            fig.add_trace(
                go.Box(
                    y=data,
                    name=classification,
                    marker_color=colors[classification],
                    showlegend=(i == 0)  # Mostrar legenda apenas no primeiro subplot
                ),
                row=row, col=col
            )

    fig.update_layout(
        title="Distribuição de Sensores por Qualidade de Saneamento",
        height=700,
        showlegend=True
    )

    st.plotly_chart(fig, use_container_width=True)


def create_impact_analysis(df):
    """Analisa o impacto de saneamento em qualidade da água."""
    st.subheader("Análise de Impacto")

    # Dividir em grupos de saneamento
    df['Grupo_Saneamento'] = pd.cut(
        df['score_saneamento'],
        bins=[0, 70, 85, 100],
        labels=['Baixo (<70)', 'Médio (70-85)', 'Alto (>85)']
    )

    # Calcular estatísticas por grupo
    sensors = ['H2S', 'OD', 'pH', 'Turbidez']

    results = []
    for grupo in ['Baixo (<70)', 'Médio (70-85)', 'Alto (>85)']:
        grupo_data = df[df['Grupo_Saneamento'] == grupo]

        if len(grupo_data) > 0:
            results.append({
                'Grupo de Saneamento': grupo,
                'N Cidades': len(grupo_data),
                'H2S Médio (ppm)': grupo_data['H2S'].mean(),
                'OD Médio (mg/L)': grupo_data['OD'].mean(),
                'pH Médio': grupo_data['pH'].mean(),
                'Turbidez Média (NTU)': grupo_data['Turbidez'].mean()
            })

    df_results = pd.DataFrame(results)

    # Formatar valores
    df_results['H2S Médio (ppm)'] = df_results['H2S Médio (ppm)'].round(2)
    df_results['OD Médio (mg/L)'] = df_results['OD Médio (mg/L)'].round(2)
    df_results['pH Médio'] = df_results['pH Médio'].round(2)
    df_results['Turbidez Média (NTU)'] = df_results['Turbidez Média (NTU)'].round(1)

    st.dataframe(df_results, use_container_width=True, hide_index=True)

    # Insights
    st.markdown("### 💡 Insights")

    if len(df_results) >= 2:
        h2s_reduction = ((df_results.iloc[0]['H2S Médio (ppm)'] -
                         df_results.iloc[-1]['H2S Médio (ppm)']) /
                        df_results.iloc[0]['H2S Médio (ppm)'] * 100)

        od_increase = ((df_results.iloc[-1]['OD Médio (mg/L)'] -
                       df_results.iloc[0]['OD Médio (mg/L)']) /
                      df_results.iloc[0]['OD Médio (mg/L)'] * 100)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Redução de H2S",
                f"{h2s_reduction:.1f}%",
                delta=f"Alto vs Baixo saneamento",
                help="Cidades com melhor saneamento têm menos H2S (sulfeto)"
            )

        with col2:
            st.metric(
                "Aumento de OD",
                f"{od_increase:.1f}%",
                delta=f"Alto vs Baixo saneamento",
                help="Cidades com melhor saneamento têm mais oxigênio dissolvido"
            )

        with col3:
            turb_reduction = ((df_results.iloc[0]['Turbidez Média (NTU)'] -
                              df_results.iloc[-1]['Turbidez Média (NTU)']) /
                             df_results.iloc[0]['Turbidez Média (NTU)'] * 100)
            st.metric(
                "Redução de Turbidez",
                f"{turb_reduction:.1f}%",
                delta=f"Alto vs Baixo saneamento",
                help="Cidades com melhor saneamento têm água mais clara"
            )


def create_multivariate_analysis(df):
    """Análise multivariada com parallel coordinates."""
    st.subheader("Análise Multivariada")

    # Normalizar dados para visualização
    cols_to_plot = ['ITA', 'ITE', 'score_saneamento', 'H2S', 'OD', 'Turbidez']

    df_normalized = df[cols_to_plot + ['municipio', 'ranking_geral']].copy()

    # Normalizar para 0-1
    for col in cols_to_plot:
        if col in ['H2S', 'Turbidez']:  # Inverter indicadores negativos
            df_normalized[col] = 1 - (df_normalized[col] - df_normalized[col].min()) / \
                                (df_normalized[col].max() - df_normalized[col].min())
        else:
            df_normalized[col] = (df_normalized[col] - df_normalized[col].min()) / \
                                (df_normalized[col].max() - df_normalized[col].min())

    # Criar parallel coordinates
    fig = go.Figure(data=
        go.Parcoords(
            line=dict(
                color=df_normalized['ranking_geral'],
                colorscale='RdYlGn_r',
                showscale=True,
                cmin=1,
                cmax=df_normalized['ranking_geral'].max(),
                colorbar=dict(title="Ranking")
            ),
            dimensions=[
                dict(label='ITA', values=df_normalized['ITA']),
                dict(label='ITE', values=df_normalized['ITE']),
                dict(label='Score Saneamento', values=df_normalized['score_saneamento']),
                dict(label='H2S (inv)', values=df_normalized['H2S']),
                dict(label='OD', values=df_normalized['OD']),
                dict(label='Turbidez (inv)', values=df_normalized['Turbidez'])
            ]
        )
    )

    fig.update_layout(
        title="Coordenadas Paralelas: Saneamento e Qualidade da Água",
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)

    st.info("""
    **Como interpretar:**
    - Cada linha representa uma cidade
    - Linhas verdes = melhores posições no ranking
    - Linhas vermelhas = posições piores
    - Observe padrões: cidades com alto ITA/ITE tendem a ter baixo H2S e alta OD
    """)


def render():
    """Renderiza a página de análise de correlação."""
    st.title("🔬 Análise de Correlação: Saneamento × Qualidade da Água")

    st.markdown("""
    Esta página analisa a **correlação entre infraestrutura de saneamento e qualidade da água**,
    demonstrando como indicadores de tratamento de água e esgoto impactam as leituras dos sensores.
    """)

    # Aviso sobre dados sintéticos
    st.warning("""
    ⚠️ **Dados de Sensores Simulados:**

    Atualmente utilizamos **dados sintéticos** de sensores baseados em correlações esperadas
    entre saneamento e qualidade da água. Os dados reais de sensores AquaGuard serão integrados
    na Fase 4.5.

    **Correlações simuladas:**
    - H2S (sulfeto) ↑ quando ITE (esgoto) ↓
    - OD (oxigênio) ↑ quando ITE ↑
    - Turbidez ↓ quando ITA (água) ↑
    """)

    # Carregar dados
    df_sanitation = load_sanitation_data()

    if df_sanitation is None:
        st.error("Não foi possível carregar dados de saneamento.")
        return

    # Gerar dados sintéticos de sensores
    with st.spinner("Gerando dados sintéticos de sensores..."):
        df_sensors = generate_synthetic_sensor_data(df_sanitation)
        df_merged = merge_sanitation_sensors(df_sanitation, df_sensors)

    st.success(f"✅ Dados carregados: {len(df_merged)} cidades com saneamento + sensores")

    # Estatísticas gerais
    st.header("📊 Estatísticas Gerais")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "H2S Médio",
            f"{df_merged['H2S'].mean():.2f} ppm",
            help="Concentração média de sulfeto de hidrogênio"
        )

    with col2:
        st.metric(
            "OD Médio",
            f"{df_merged['OD'].mean():.2f} mg/L",
            help="Oxigênio dissolvido médio"
        )

    with col3:
        st.metric(
            "pH Médio",
            f"{df_merged['pH'].mean():.2f}",
            help="pH médio da água"
        )

    with col4:
        st.metric(
            "Turbidez Média",
            f"{df_merged['Turbidez'].mean():.1f} NTU",
            help="Turbidez média"
        )

    st.divider()

    # Tabs de análise
    tab1, tab2, tab3, tab4 = st.tabs([
        "🔥 Heatmap",
        "📈 Scatter Plots",
        "📊 Comparações",
        "🌐 Multivariada"
    ])

    with tab1:
        st.header("Matriz de Correlação")
        corr_matrix = create_correlation_heatmap(df_merged)

        # Destacar correlações importantes
        st.subheader("Correlações Mais Fortes")

        sanitation_cols = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR', 'score_saneamento']
        sensor_cols = ['H2S', 'OD', 'pH', 'Turbidez']

        strong_corr = []
        for san in sanitation_cols:
            for sens in sensor_cols:
                corr = corr_matrix.loc[san, sens]
                if abs(corr) > 0.5:  # Correlação moderada a forte
                    strong_corr.append({
                        'Saneamento': san,
                        'Sensor': sens,
                        'Correlação': corr,
                        'Tipo': 'Positiva' if corr > 0 else 'Negativa'
                    })

        if strong_corr:
            df_strong = pd.DataFrame(strong_corr)
            df_strong = df_strong.sort_values('Correlação', key=abs, ascending=False)
            df_strong['Correlação'] = df_strong['Correlação'].round(3)

            st.dataframe(df_strong, use_container_width=True, hide_index=True)

    with tab2:
        st.header("Análise de Scatter Plots")

        col1, col2 = st.columns(2)

        with col1:
            sanitation_indicator = st.selectbox(
                "Indicador de Saneamento:",
                ['ITA', 'ITE', 'IUE', 'ITR', 'score_saneamento']
            )

        with col2:
            sensor_indicator = st.selectbox(
                "Sensor:",
                ['H2S', 'OD', 'pH', 'Turbidez']
            )

        create_scatter_analysis(df_merged, sanitation_indicator, sensor_indicator)

        # Análises pré-definidas importantes
        st.subheader("Correlações Importantes")

        st.markdown("**ITE (Tratamento de Esgoto) × H2S**")
        create_scatter_analysis(df_merged, 'ITE', 'H2S')

        st.markdown("**ITE (Tratamento de Esgoto) × OD (Oxigênio)**")
        create_scatter_analysis(df_merged, 'ITE', 'OD')

    with tab3:
        st.header("Comparações por Nível de Saneamento")
        create_comparative_boxplot(df_merged)

        st.divider()

        create_impact_analysis(df_merged)

    with tab4:
        st.header("Análise Multivariada")
        create_multivariate_analysis(df_merged)

    # Footer
    st.divider()
    st.markdown("""
    **Metodologia:**
    - Dados de saneamento: Ranking oficial 2025
    - Dados de sensores: Simulados (aguardando integração real)
    - Correlações baseadas em literatura científica sobre saneamento e qualidade da água

    **Próximos passos (Fase 4.5):**
    - Integrar dados reais de sensores AquaGuard
    - Validar correlações com dados observacionais
    - Treinar modelos preditivos com target correto (H2S, OD, pH)
    """)


if __name__ == "__main__":
    render()
