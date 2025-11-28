"""
Página do Dashboard - Ranking de Saneamento Básico
===================================================

Visualizações interativas do Ranking de Saneamento Básico no Brasil,
permitindo análise comparativa entre cidades e estados.

Autor: Claude Code
Data: 2025-01-18
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

# Adicionar diretório raiz ao path
ROOT_DIR = Path(__file__).parent.parent
sys.path.append(str(ROOT_DIR))

from src.utils import create_sanitation_features


def load_sanitation_data():
    """Carrega dados de saneamento processados."""
    try:
        data_path = ROOT_DIR / "data" / "ranking_saneamento" / "processed" / "ranking_2025_features.csv"

        if not data_path.exists():
            st.error(f"Arquivo de dados não encontrado: {data_path}")
            return None

        df = pd.read_csv(data_path)
        return df

    except Exception as e:
        st.error(f"Erro ao carregar dados: {e}")
        return None


def create_ranking_table(df, n_cities=10, order='top'):
    """
    Cria tabela de ranking.

    Args:
        df: DataFrame com dados
        n_cities: Número de cidades a mostrar
        order: 'top' ou 'bottom'
    """
    if order == 'top':
        df_filtered = df.nsmallest(n_cities, 'ranking_geral')
        title = f"🏆 Top {n_cities} Cidades - Ranking de Saneamento 2025"
    else:
        df_filtered = df.nlargest(n_cities, 'ranking_geral')
        title = f"⚠️ Bottom {n_cities} Cidades - Ranking de Saneamento 2025"

    # Selecionar colunas relevantes
    cols_display = ['ranking_geral', 'municipio', 'uf', 'nota_total',
                   'ITA', 'ITE', 'IUE', 'ITR']

    df_display = df_filtered[cols_display].copy()

    # Renomear colunas para melhor visualização
    df_display.columns = ['Ranking', 'Município', 'UF', 'Nota Total',
                         'Água (%)', 'Esgoto (%)', 'Universalização (%)', 'Reúso (%)']

    # Formatar valores
    df_display['Nota Total'] = df_display['Nota Total'].round(2)
    df_display['Água (%)'] = df_display['Água (%)'].round(1)
    df_display['Esgoto (%)'] = df_display['Esgoto (%)'].round(1)
    df_display['Universalização (%)'] = df_display['Universalização (%)'].round(1)
    df_display['Reúso (%)'] = df_display['Reúso (%)'].round(1)

    st.subheader(title)
    st.dataframe(
        df_display,
        use_container_width=True,
        hide_index=True
    )


def create_state_comparison(df):
    """Cria gráfico de comparação por estado."""
    # Calcular médias por estado
    df_state = df.groupby('uf').agg({
        'ITA': 'mean',
        'ITE': 'mean',
        'IUE': 'mean',
        'ITR': 'mean',
        'nota_total': 'mean',
        'municipio': 'count'
    }).reset_index()

    df_state.columns = ['UF', 'ITA', 'ITE', 'IUE', 'ITR', 'Nota Média', 'N Cidades']

    # Ordenar por nota média
    df_state = df_state.sort_values('Nota Média', ascending=False)

    # Criar gráfico de barras
    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=df_state['UF'],
        y=df_state['Nota Média'],
        text=df_state['Nota Média'].round(2),
        textposition='outside',
        marker=dict(
            color=df_state['Nota Média'],
            colorscale='RdYlGn',
            showscale=True,
            colorbar=dict(title="Nota")
        ),
        hovertemplate='<b>%{x}</b><br>' +
                     'Nota Média: %{y:.2f}<br>' +
                     'N Cidades: %{customdata}<br>' +
                     '<extra></extra>',
        customdata=df_state['N Cidades']
    ))

    fig.update_layout(
        title="Comparação de Saneamento por Estado (Média)",
        xaxis_title="Estado",
        yaxis_title="Nota Média",
        height=500,
        showlegend=False
    )

    st.plotly_chart(fig, use_container_width=True)

    return df_state


def create_indicator_distribution(df):
    """Cria gráficos de distribuição dos indicadores."""
    indicators = {
        'ITA': 'Índice de Tratamento de Água (%)',
        'ITE': 'Índice de Tratamento de Esgoto (%)',
        'IUE': 'Índice de Universalização de Esgoto (%)',
        'ITR': 'Índice de Tratamento e Reúso (%)'
    }

    # Criar subplots
    cols = st.columns(2)

    for i, (indicator, label) in enumerate(indicators.items()):
        with cols[i % 2]:
            fig = px.histogram(
                df,
                x=indicator,
                nbins=20,
                title=label,
                labels={indicator: 'Valor (%)'},
                color_discrete_sequence=['#1f77b4']
            )

            # Adicionar linha vertical para a média
            mean_val = df[indicator].mean()
            fig.add_vline(
                x=mean_val,
                line_dash="dash",
                line_color="red",
                annotation_text=f"Média: {mean_val:.1f}%",
                annotation_position="top"
            )

            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)


def create_scatter_comparison(df):
    """Cria scatter plot para comparação entre indicadores."""
    st.subheader("Análise de Correlação: Água vs Esgoto")

    fig = px.scatter(
        df,
        x='ITA',
        y='ITE',
        color='uf',
        size='nota_total',
        hover_data=['municipio', 'ranking_geral'],
        title='Correlação entre Tratamento de Água e Esgoto',
        labels={
            'ITA': 'Índice de Tratamento de Água (%)',
            'ITE': 'Índice de Tratamento de Esgoto (%)',
            'uf': 'Estado',
            'nota_total': 'Nota Total'
        },
        height=600
    )

    # Adicionar linha de tendência
    fig.add_trace(
        go.Scatter(
            x=[df['ITA'].min(), df['ITA'].max()],
            y=[df['ITA'].min(), df['ITA'].max()],
            mode='lines',
            name='Linha de igualdade',
            line=dict(dash='dash', color='gray')
        )
    )

    st.plotly_chart(fig, use_container_width=True)

    # Estatísticas de correlação
    correlation = df['ITA'].corr(df['ITE'])

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Correlação ITA × ITE", f"{correlation:.3f}")
    with col2:
        cities_above = len(df[df['ITA'] > df['ITE']])
        st.metric("Cidades com Água > Esgoto", cities_above)
    with col3:
        gap_mean = (df['ITA'] - df['ITE']).mean()
        st.metric("Gap Médio (Água - Esgoto)", f"{gap_mean:.1f}%")


def create_map_visualization(df):
    """Cria mapa do Brasil com indicadores de saneamento."""
    st.subheader("Mapa de Saneamento por Estado")

    # Calcular médias por estado
    df_state = df.groupby('uf').agg({
        'nota_total': 'mean',
        'ITA': 'mean',
        'ITE': 'mean',
        'municipio': 'count'
    }).reset_index()

    # Mapeamento de códigos UF para nomes completos (necessário para o mapa)
    uf_names = {
        'SP': 'São Paulo', 'RJ': 'Rio de Janeiro', 'MG': 'Minas Gerais',
        'BA': 'Bahia', 'PR': 'Paraná', 'GO': 'Goiás',
        'DF': 'Distrito Federal', 'TO': 'Tocantins'
    }

    df_state['Estado'] = df_state['uf'].map(uf_names)

    # Criar gráfico de choropleth (simplificado - bar chart por limitação de dados geográficos)
    fig = px.bar(
        df_state.sort_values('nota_total', ascending=True),
        y='uf',
        x='nota_total',
        orientation='h',
        color='nota_total',
        color_continuous_scale='RdYlGn',
        title='Nota de Saneamento por Estado',
        labels={'nota_total': 'Nota Média', 'uf': 'Estado'},
        hover_data={'ITA': ':.1f', 'ITE': ':.1f', 'municipio': True}
    )

    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)


def create_detailed_city_view(df):
    """Cria visualização detalhada por cidade."""
    st.subheader("Análise Detalhada por Cidade")

    # Selector de cidade
    cities = sorted(df['municipio'].unique())
    selected_city = st.selectbox("Selecione uma cidade:", cities)

    # Filtrar dados da cidade
    city_data = df[df['municipio'] == selected_city].iloc[0]

    # Exibir métricas principais
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Ranking Nacional",
            f"#{int(city_data['ranking_geral'])}",
            help="Posição no ranking nacional"
        )

    with col2:
        st.metric(
            "Nota Total",
            f"{city_data['nota_total']:.2f}",
            help="Nota geral de saneamento (0-10)"
        )

    with col3:
        percentile = (1 - (city_data['ranking_geral'] - 1) / len(df)) * 100
        st.metric(
            "Percentil",
            f"{percentile:.0f}%",
            help="Melhor que X% das cidades"
        )

    with col4:
        classification = "Excelente" if city_data['nota_total'] >= 9 else \
                        "Bom" if city_data['nota_total'] >= 7 else \
                        "Regular" if city_data['nota_total'] >= 5 else "Ruim"
        st.metric(
            "Classificação",
            classification
        )

    # Gráfico radar dos indicadores
    st.subheader("Indicadores de Saneamento")

    indicators = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR']
    values = [city_data[ind] for ind in indicators]

    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=values,
        theta=['Tratamento Água', 'Univ. Água', 'Tratamento Esgoto',
               'Univ. Esgoto', 'Reúso'],
        fill='toself',
        name=selected_city,
        line=dict(color='blue')
    ))

    # Adicionar média nacional para comparação
    avg_values = [df[ind].mean() for ind in indicators]
    fig.add_trace(go.Scatterpolar(
        r=avg_values,
        theta=['Tratamento Água', 'Univ. Água', 'Tratamento Esgoto',
               'Univ. Esgoto', 'Reúso'],
        fill='toself',
        name='Média Nacional',
        line=dict(color='gray', dash='dash')
    ))

    fig.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )
        ),
        showlegend=True,
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)

    # Tabela com todos os indicadores
    st.subheader("Detalhamento Completo")

    details = {
        'Indicador': [
            'ITA - Tratamento de Água',
            'IUA - Universalização de Água',
            'ITE - Tratamento de Esgoto',
            'IUE - Universalização de Esgoto',
            'ITR - Tratamento e Reúso'
        ],
        'Valor': [
            f"{city_data['ITA']:.1f}%",
            f"{city_data['IUA']:.1f}%",
            f"{city_data['ITE']:.1f}%",
            f"{city_data['IUE']:.1f}%",
            f"{city_data['ITR']:.1f}%"
        ],
        'Média Nacional': [
            f"{df['ITA'].mean():.1f}%",
            f"{df['IUA'].mean():.1f}%",
            f"{df['ITE'].mean():.1f}%",
            f"{df['IUE'].mean():.1f}%",
            f"{df['ITR'].mean():.1f}%"
        ],
        'Diferença': [
            f"{city_data['ITA'] - df['ITA'].mean():+.1f}%",
            f"{city_data['IUA'] - df['IUA'].mean():+.1f}%",
            f"{city_data['ITE'] - df['ITE'].mean():+.1f}%",
            f"{city_data['IUE'] - df['IUE'].mean():+.1f}%",
            f"{city_data['ITR'] - df['ITR'].mean():+.1f}%"
        ]
    }

    df_details = pd.DataFrame(details)
    st.dataframe(df_details, use_container_width=True, hide_index=True)


def render():
    """Renderiza a página de ranking de saneamento."""
    st.title("🏆 Ranking de Saneamento Básico no Brasil")

    st.markdown("""
    Análise interativa do **Ranking de Saneamento Básico 2025**, baseado em dados
    oficiais das 100 maiores cidades do Brasil.

    **Indicadores avaliados:**
    - **ITA:** Índice de Tratamento de Água
    - **IUA:** Índice de Universalização de Água
    - **ITE:** Índice de Tratamento de Esgoto
    - **IUE:** Índice de Universalização de Esgoto
    - **ITR:** Índice de Tratamento e Reúso de Água
    """)

    # Carregar dados
    df = load_sanitation_data()

    if df is None:
        st.error("Não foi possível carregar os dados de saneamento.")
        st.info("Execute primeiro: `poetry run python scripts/feature_engineering_sanitation.py`")
        return

    # Estatísticas gerais
    st.header("📊 Visão Geral")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total de Cidades",
            len(df),
            help="Número de cidades no ranking"
        )

    with col2:
        st.metric(
            "Nota Média Nacional",
            f"{df['nota_total'].mean():.2f}",
            help="Média das notas de saneamento"
        )

    with col3:
        st.metric(
            "ITA Médio",
            f"{df['ITA'].mean():.1f}%",
            help="Média de tratamento de água"
        )

    with col4:
        st.metric(
            "ITE Médio",
            f"{df['ITE'].mean():.1f}%",
            help="Média de tratamento de esgoto"
        )

    st.divider()

    # Tabs para diferentes visualizações
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Rankings",
        "🗺️ Por Estado",
        "📈 Distribuições",
        "🔍 Correlações",
        "🏙️ Por Cidade"
    ])

    with tab1:
        st.header("Rankings de Cidades")

        col1, col2 = st.columns(2)

        with col1:
            n_top = st.slider("Número de cidades (Top)", 5, 20, 10, key='top')

        with col2:
            n_bottom = st.slider("Número de cidades (Bottom)", 5, 20, 10, key='bottom')

        create_ranking_table(df, n_cities=n_top, order='top')
        st.divider()
        create_ranking_table(df, n_cities=n_bottom, order='bottom')

    with tab2:
        st.header("Comparação por Estado")
        df_state = create_state_comparison(df)

        st.subheader("Tabela Detalhada por Estado")

        # Formatar tabela
        df_state_display = df_state.copy()
        df_state_display['Nota Média'] = df_state_display['Nota Média'].round(2)
        df_state_display['ITA'] = df_state_display['ITA'].round(1)
        df_state_display['ITE'] = df_state_display['ITE'].round(1)
        df_state_display['IUE'] = df_state_display['IUE'].round(1)
        df_state_display['ITR'] = df_state_display['ITR'].round(1)

        st.dataframe(df_state_display, use_container_width=True, hide_index=True)

        create_map_visualization(df)

    with tab3:
        st.header("Distribuição dos Indicadores")
        create_indicator_distribution(df)

    with tab4:
        st.header("Análise de Correlações")
        create_scatter_comparison(df)

    with tab5:
        st.header("Análise Detalhada por Cidade")
        create_detailed_city_view(df)

    # Footer com informações
    st.divider()
    st.markdown("""
    **Fonte dos dados:** Ranking de Saneamento Básico no Brasil 2025

    **Nota:** Este dashboard apresenta dados das cidades do top ranking.
    Para análise completa de todas as 100 cidades, execute o processamento completo dos dados.
    """)


if __name__ == "__main__":
    render()
