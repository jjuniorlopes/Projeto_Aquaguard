"""
Dashboard Streamlit para análise de qualidade da água - AquaGuard
"""

import sys
from pathlib import Path

# Adicionar o diretório raiz ao path
root_dir = Path(__file__).parent.parent
sys.path.append(str(root_dir))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

from src.database_connector import DatabaseConnector
from config.database import TABLES

# Configuração da página
st.set_page_config(
    page_title="AquaGuard - Dashboard de Qualidade da Água",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS customizado
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #1E88E5;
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
    </style>
    """, unsafe_allow_html=True)


@st.cache_resource
def get_database_connection():
    """Cria conexão com banco de dados (cached)"""
    db = DatabaseConnector()
    if db.connect():
        return db
    return None


@st.cache_data(ttl=300)  # Cache por 5 minutos
def load_data(limit=None):
    """Carrega dados do banco (cached)"""
    db = get_database_connection()
    if db:
        df = db.get_all_sensors_data(limit=limit)
        if df is not None and not df.empty:
            # Converter DATA_REGISTRO para datetime
            if 'DATA_REGISTRO' in df.columns:
                df['DATA_REGISTRO'] = pd.to_datetime(df['DATA_REGISTRO'])
            return df
    return None


def show_header():
    """Exibe cabeçalho do dashboard"""
    st.markdown('<h1 class="main-header">💧 AquaGuard - Monitoramento de Qualidade da Água</h1>',
                unsafe_allow_html=True)
    st.markdown("---")


def show_kpis(df):
    """Exibe KPIs principais"""
    st.subheader("📊 Indicadores Principais")

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        avg_temp = df['TEMPERATURA'].mean()
        st.metric(
            "🌡️ Temperatura Média",
            f"{avg_temp:.2f} °C",
            delta=f"{df['TEMPERATURA'].std():.2f} σ"
        )

    with col2:
        avg_ph = df['PH'].mean()
        ph_status = "✅" if 6.0 <= avg_ph <= 9.0 else "⚠️"
        st.metric(
            f"{ph_status} pH Médio",
            f"{avg_ph:.2f}",
            delta="Normal" if 6.0 <= avg_ph <= 9.0 else "Anormal"
        )

    with col3:
        avg_od_sat = df['OD_SAT'].mean()
        od_status = "✅" if avg_od_sat >= 80 else "⚠️"
        st.metric(
            f"{od_status} OD Saturação",
            f"{avg_od_sat:.1f}%",
            delta="Ideal" if avg_od_sat >= 80 else "Baixo"
        )

    with col4:
        avg_od_mgl = df['OD_MGL'].mean()
        st.metric(
            "💧 OD (mg/L)",
            f"{avg_od_mgl:.2f} mg/L",
            delta=f"{df['OD_MGL'].std():.2f} σ"
        )

    with col5:
        avg_h2s = df['H2S'].mean()
        h2s_status = "⚠️" if avg_h2s > 0 else "✅"
        st.metric(
            f"{h2s_status} H2S Médio",
            f"{avg_h2s:.2f}",
            delta="Detectável" if avg_h2s > 0 else "OK"
        )


def show_time_series(df):
    """Exibe gráficos de séries temporais"""
    st.subheader("📈 Séries Temporais")

    # Seletor de variável
    col1, col2 = st.columns([3, 1])

    with col1:
        variable = st.selectbox(
            "Selecione a variável para visualizar:",
            ['TEMPERATURA', 'PH', 'OD_SAT', 'OD_MGL', 'H2S', 'VEL_VENTO']
        )

    with col2:
        show_points = st.checkbox("Mostrar pontos", value=True)

    # Criar gráfico
    fig = go.Figure()

    if 'DATA_REGISTRO' in df.columns:
        df_sorted = df.sort_values('DATA_REGISTRO')

        fig.add_trace(go.Scatter(
            x=df_sorted['DATA_REGISTRO'],
            y=df_sorted[variable],
            mode='lines+markers' if show_points else 'lines',
            name=variable,
            line=dict(color='#1E88E5', width=2),
            marker=dict(size=6)
        ))

        # Adicionar linhas de referência para pH
        if variable == 'PH':
            fig.add_hline(y=6.0, line_dash="dash", line_color="green",
                         annotation_text="Mínimo Ideal (6.0)")
            fig.add_hline(y=9.0, line_dash="dash", line_color="green",
                         annotation_text="Máximo Ideal (9.0)")

        # Adicionar linha de referência para OD_SAT
        elif variable == 'OD_SAT':
            fig.add_hline(y=80, line_dash="dash", line_color="green",
                         annotation_text="Ideal (>80%)")

        fig.update_layout(
            title=f'Evolução Temporal - {variable}',
            xaxis_title='Data/Hora',
            yaxis_title=variable,
            hovermode='x unified',
            height=500
        )

        st.plotly_chart(fig, use_container_width=True)


def show_distributions(df):
    """Exibe distribuições das variáveis"""
    st.subheader("📊 Distribuições")

    col1, col2 = st.columns(2)

    numeric_cols = ['TEMPERATURA', 'PH', 'H2S', 'VEL_VENTO', 'OD_SAT', 'OD_MGL']

    with col1:
        var1 = st.selectbox("Variável 1:", numeric_cols, index=0)
        fig1 = px.histogram(df, x=var1, nbins=30,
                           title=f'Distribuição de {var1}',
                           color_discrete_sequence=['#1E88E5'])
        fig1.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig1, use_container_width=True)

    with col2:
        var2 = st.selectbox("Variável 2:", numeric_cols, index=4)
        fig2 = px.histogram(df, x=var2, nbins=30,
                           title=f'Distribuição de {var2}',
                           color_discrete_sequence=['#43A047'])
        fig2.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig2, use_container_width=True)


def show_correlations(df):
    """Exibe matriz de correlação"""
    st.subheader("🔗 Análise de Correlações")

    numeric_cols = ['TEMPERATURA', 'PH', 'H2S', 'VEL_VENTO', 'PAS', 'PAD', 'OD_SAT', 'OD_MGL']
    correlation_matrix = df[numeric_cols].corr()

    fig = px.imshow(
        correlation_matrix,
        labels=dict(color="Correlação"),
        x=numeric_cols,
        y=numeric_cols,
        color_continuous_scale='RdBu_r',
        aspect="auto",
        title="Matriz de Correlação entre Variáveis"
    )

    fig.update_layout(height=600)
    st.plotly_chart(fig, use_container_width=True)


def show_scatter(df):
    """Exibe gráficos de dispersão"""
    st.subheader("🔍 Análise de Dispersão")

    col1, col2, col3 = st.columns(3)

    numeric_cols = ['TEMPERATURA', 'PH', 'H2S', 'VEL_VENTO', 'OD_SAT', 'OD_MGL', 'PAS', 'PAD']

    with col1:
        x_var = st.selectbox("Eixo X:", numeric_cols, index=0)

    with col2:
        y_var = st.selectbox("Eixo Y:", numeric_cols, index=4)

    with col3:
        color_by = st.selectbox("Colorir por:", ['LOCAL'] + numeric_cols, index=0)

    fig = px.scatter(
        df, x=x_var, y=y_var,
        color=color_by,
        title=f'{y_var} vs {x_var}',
        trendline="ols",
        hover_data=['DATA_REGISTRO', 'LOCAL']
    )

    fig.update_layout(height=500)
    st.plotly_chart(fig, use_container_width=True)


def show_local_analysis(df):
    """Exibe análise por local"""
    st.subheader("📍 Análise por Local")

    if 'LOCAL' in df.columns:
        locals = df['LOCAL'].unique()

        col1, col2 = st.columns(2)

        with col1:
            # Contagem por local
            local_counts = df['LOCAL'].value_counts()
            fig1 = px.pie(
                values=local_counts.values,
                names=local_counts.index,
                title="Distribuição de Leituras por Local"
            )
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            # Box plot por local
            variable = st.selectbox(
                "Selecione variável para comparação:",
                ['TEMPERATURA', 'PH', 'OD_SAT', 'OD_MGL', 'H2S']
            )

            fig2 = px.box(
                df, x='LOCAL', y=variable,
                title=f'{variable} por Local',
                color='LOCAL'
            )
            st.plotly_chart(fig2, use_container_width=True)


def show_data_quality(df):
    """Exibe informações sobre qualidade dos dados"""
    st.subheader("🔍 Qualidade dos Dados")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Valores Nulos")
        null_counts = df.isnull().sum()
        null_pct = (null_counts / len(df)) * 100
        null_df = pd.DataFrame({
            'Coluna': null_counts.index,
            'Valores Nulos': null_counts.values,
            'Percentual': null_pct.values
        })
        null_df = null_df[null_df['Valores Nulos'] > 0].sort_values('Valores Nulos', ascending=False)

        if len(null_df) > 0:
            st.dataframe(null_df, use_container_width=True)
        else:
            st.success("✅ Nenhum valor nulo encontrado!")

    with col2:
        st.markdown("#### Estatísticas Descritivas")
        st.dataframe(df.describe(), use_container_width=True)


def show_raw_data(df):
    """Exibe dados brutos"""
    st.subheader("📋 Dados Brutos")

    col1, col2 = st.columns([3, 1])

    with col1:
        st.markdown(f"**Total de registros:** {len(df):,}")

    with col2:
        download_csv = st.download_button(
            label="📥 Baixar CSV",
            data=df.to_csv(index=False).encode('utf-8'),
            file_name=f'aquaguard_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
            mime='text/csv'
        )

    # Filtros
    with st.expander("🔧 Filtros"):
        col1, col2, col3 = st.columns(3)

        with col1:
            if 'LOCAL' in df.columns:
                locals = ['Todos'] + list(df['LOCAL'].unique())
                selected_local = st.selectbox("Local:", locals)
                if selected_local != 'Todos':
                    df = df[df['LOCAL'] == selected_local]

        with col2:
            if 'DATA_REGISTRO' in df.columns:
                min_date = df['DATA_REGISTRO'].min()
                max_date = df['DATA_REGISTRO'].max()
                date_range = st.date_input(
                    "Período:",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date
                )

        with col3:
            max_rows = st.number_input("Máximo de linhas:",
                                      min_value=10,
                                      max_value=10000,
                                      value=100)

    st.dataframe(df.head(max_rows), use_container_width=True)


def main():
    """Função principal"""

    # Header
    show_header()

    # Sidebar
    with st.sidebar:
        st.image("https://via.placeholder.com/300x100/1E88E5/FFFFFF?text=AquaGuard",
                use_container_width=True)
        st.markdown("---")

        st.markdown("### ⚙️ Configurações")

        # Seletor de limite de dados
        data_limit = st.slider(
            "Limite de registros:",
            min_value=100,
            max_value=10000,
            value=1000,
            step=100,
            help="Limitar quantidade de dados para melhor performance"
        )

        # Botão de atualização
        if st.button("🔄 Atualizar Dados", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

        st.markdown("---")

        # Informações
        st.markdown("### 📊 Sobre")
        st.info("""
        **AquaGuard Dashboard**

        Sistema de monitoramento de qualidade da água com análise em tempo real.

        **Versão:** 0.1.0
        """)

        st.markdown("---")

        # Referências de qualidade
        with st.expander("📖 Valores de Referência"):
            st.markdown("""
            **CONAMA 357/2005**

            - **pH:** 6.0 - 9.0
            - **OD:** ≥ 5 mg/L (Classe 2)
            - **H2S:** Não detectável
            - **OD Saturação:** > 80%
            """)

    # Carregar dados
    with st.spinner('Carregando dados do banco...'):
        df = load_data(limit=data_limit)

    if df is None or df.empty:
        st.error("❌ Erro ao carregar dados do banco de dados. Verifique a conexão.")
        return

    st.success(f"✅ {len(df):,} registros carregados com sucesso!")

    # Tabs principais
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 Visão Geral",
        "📈 Séries Temporais",
        "📉 Distribuições",
        "🔗 Correlações",
        "📍 Análise por Local",
        "📋 Dados Brutos"
    ])

    with tab1:
        show_kpis(df)
        st.markdown("---")
        show_data_quality(df)
        st.markdown("---")
        show_scatter(df)

    with tab2:
        show_time_series(df)

    with tab3:
        show_distributions(df)

    with tab4:
        show_correlations(df)

    with tab5:
        show_local_analysis(df)

    with tab6:
        show_raw_data(df)

    # Footer
    st.markdown("---")
    st.markdown(
        "<div style='text-align: center; color: #666;'>"
        "💧 AquaGuard - Sistema de Monitoramento de Qualidade da Água | "
        f"Última atualização: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
