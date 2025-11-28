# src/utils.py
# funções para EDA, pré-processamento de documentos para RAG e funções de plotagem para o Streamlit

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from pathlib import Path
from typing import List, Dict
import re
import altair as alt # Para gráficos interativos no Streamlit

# --- Funções de Preparação de Dados para ML (do ml_models.py, mas utilitárias) ---
def preprocess_data(df):
    """
    Realiza a limpeza e tratamento inicial dos dados.
    - Trata valores ausentes (imputação com média/mediana para numéricos, moda para categóricos).
    - Identifica e trata outliers (ex: substituição por limites de IQR, ou capping).
    """
    df_cleaned = df.copy()

    # Tratar colunas numéricas: imputar com a mediana para robustez contra outliers
    numeric_cols = df_cleaned.select_dtypes(include=np.number).columns
    for col in numeric_cols:
        df_cleaned[col] = pd.to_numeric(df_cleaned[col], errors='coerce') # Garantir que são numéricas
        if df_cleaned[col].isnull().any():
            median_val = df_cleaned[col].median()
            df_cleaned[col].fillna(median_val, inplace=True)
            st.info(f"Valores ausentes na coluna '{col}' preenchidos com a mediana: {median_val:.2f}")

        # Tratar outliers usando IQR (Interquartile Range) - Capping
        Q1 = df_cleaned[col].quantile(0.25)
        Q3 = df_cleaned[col].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        outliers_count = df_cleaned[(df_cleaned[col] < lower_bound) | (df_cleaned[col] > upper_bound)].shape[0]
        if outliers_count > 0:
            df_cleaned[col] = np.where(df_cleaned[col] < lower_bound, lower_bound, df_cleaned[col])
            df_cleaned[col] = np.where(df_cleaned[col] > upper_bound, upper_bound, df_cleaned[col])
            st.warning(f"Foram identificados e tratados {outliers_count} outliers na coluna '{col}'. Valores foram limitados entre {lower_bound:.2f} e {upper_bound:.2f}.")
    
    # Tratar colunas categóricas (se houver): imputar com a moda
    categorical_cols = df_cleaned.select_dtypes(include='object').columns
    for col in categorical_cols:
        if df_cleaned[col].isnull().any():
            mode_val = df_cleaned[col].mode()[0] # mode() retorna uma Series
            df_cleaned[col].fillna(mode_val, inplace=True)
            st.info(f"Valores ausentes na coluna '{col}' preenchidos com a moda: '{mode_val}'.")

    return df_cleaned

def create_engineering_features(df):
    """
    Cria novas features a partir das existentes.
    Exemplos: relações, médias móveis, categorização de pH.
    """
    df_engineered = df.copy()

    # Exemplo 1: Ratio H2S para OD (Pode indicar maior toxicidade proporcional)
    # Evitar divisão por zero, substituir por NaN e imputar se necessário
    df_engineered['H2S_OD_Ratio'] = np.where(df_engineered['OD_MGL'] != 0, 
                                            df_engineered['H2S'] / df_engineered['OD_MGL'], 
                                            np.nan)
    if df_engineered['H2S_OD_Ratio'].isnull().any():
        df_engineered['H2S_OD_Ratio'].fillna(df_engineered['H2S_OD_Ratio'].median(), inplace=True)
        st.info("Valores NaN em 'H2S_OD_Ratio' preenchidos com a mediana.")

    # Exemplo 2: Categoria de pH
    # 'Ácido': < 6.5, 'Neutro': 6.5-7.5, 'Básico': > 7.5
    df_engineered['PH_Category'] = pd.cut(df_engineered['PH'], 
                                        bins=[0, 6.5, 7.5, np.inf], 
                                        labels=['Ácido', 'Neutro', 'Básico'], 
                                        right=False)
    st.info("Criada nova feature 'PH_Category'.")

    # Exemplo 3: Interação Temperatura * H2S
    df_engineered['Temp_H2S_Interaction'] = df_engineered['TEMPERATURA'] * df_engineered['H2S']
    st.info("Criada nova feature 'Temp_H2S_Interaction'.")

    # Se a coluna DATA_REGISTRO existe e é datetime, crie features temporais
    if 'DATA_REGISTRO' in df_engineered.columns and pd.api.types.is_datetime64_any_dtype(df_engineered['DATA_REGISTRO']):
        df_engineered['Ano'] = df_engineered['DATA_REGISTRO'].dt.year
        df_engineered['Mes'] = df_engineered['DATA_REGISTRO'].dt.month
        df_engineered['DiaDaSemana'] = df_engineered['DATA_REGISTRO'].dt.dayofweek
        df_engineered['Hora'] = df_engineered['DATA_REGISTRO'].dt.hour
        st.info("Criadas features temporais (Ano, Mês, DiaDaSemana, Hora) a partir de 'DATA_REGISTRO'.")

    return df_engineered

# --- Funções de Análise Exploratória de Dados (EDA) ---

def plot_histograms(df, columns, title="Distribuição das Variáveis"):
    """Plota histogramas para colunas numéricas."""
    st.subheader(f"📊 {title}")
    num_cols = len(columns)
    if num_cols == 0:
        st.write("Nenhuma coluna numérica para plotar histograma.")
        return

    # Ajusta o layout para 2 gráficos por linha
    num_rows = (num_cols + 1) // 2
    fig, axes = plt.subplots(num_rows, 2, figsize=(15, 5 * num_rows))
    axes = axes.flatten() # Achata o array de eixos para fácil iteração

    for i, col in enumerate(columns):
        if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
            sns.histplot(df[col], kde=True, ax=axes[i])
            axes[i].set_title(f'Histograma de {col}')
            axes[i].set_xlabel(col)
            axes[i].set_ylabel('Frequência')
        else:
            axes[i].set_visible(False) # Oculta o eixo se a coluna não for numérica ou não existir
    
    # Remove eixos não utilizados se o número de colunas for ímpar
    for j in range(i + 1, len(axes)):
        axes[j].set_visible(False)

    plt.tight_layout()
    st.pyplot(fig)

def plot_boxplots(df, columns, title="Detecção de Outliers e Distribuição"):
    """Plota box plots para colunas numéricas."""
    st.subheader(f"📊 {title}")
    num_cols = len(columns)
    if num_cols == 0:
        st.write("Nenhuma coluna numérica para plotar boxplot.")
        return

    num_rows = (num_cols + 1) // 2
    fig, axes = plt.subplots(num_rows, 2, figsize=(15, 5 * num_rows))
    axes = axes.flatten()

    for i, col in enumerate(columns):
        if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
            sns.boxplot(y=df[col], ax=axes[i])
            axes[i].set_title(f'Box Plot de {col}')
            axes[i].set_ylabel(col)
        else:
            axes[i].set_visible(False)
    
    for j in range(i + 1, len(axes)):
        axes[j].set_visible(False)

    plt.tight_layout()
    st.pyplot(fig)

def plot_correlation_heatmap(df, columns=None, title="Mapa de Calor de Correlação"):
    """Plota um mapa de calor de correlação para colunas numéricas."""
    st.subheader(f"📊 {title}")
    if columns:
        corr_df = df[columns].select_dtypes(include=np.number).corr()
    else:
        corr_df = df.select_dtypes(include=np.number).corr()
    
    if corr_df.empty:
        st.write("Nenhuma coluna numérica para calcular correlação.")
        return

    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(corr_df, annot=True, cmap='coolwarm', fmt=".2f", linewidths=.5, ax=ax)
    plt.title(title)
    st.pyplot(fig)

def plot_time_series(df, time_col, value_col, title="Tendência Temporal"):
    """Plota uma série temporal usando Altair."""
    if time_col not in df.columns or value_col not in df.columns:
        st.error(f"Colunas '{time_col}' ou '{value_col}' não encontradas no DataFrame para plotar série temporal.")
        return
    
    if not pd.api.types.is_datetime64_any_dtype(df[time_col]):
        st.error(f"A coluna '{time_col}' não é do tipo datetime. Não é possível plotar série temporal.")
        return

    st.subheader(f"📊 {title} de {value_col}")
    chart = alt.Chart(df).mark_line().encode(
        x=alt.X(time_col, title='Data de Registro'),
        y=alt.Y(value_col, title=value_col),
        tooltip=[time_col, value_col]
    ).properties(
        title=title
    ).interactive()
    st.altair_chart(chart, use_container_width=True)

# --- Funções para RAG (documentos) ---

def _clean_text(s: str) -> str:
    """Limpa espaços em branco excessivos de uma string."""
    return re.sub(r"\s+", " ", s or "").strip()

def extrair_trecho(texto: str, query: str, janela: int = 240) -> str:
    """Extrai um trecho relevante de texto em torno de uma query."""
    txt = _clean_text(texto)
    # Tenta encontrar termos da query, ignorando termos muito curtos
    termos = [t.lower() for t in re.findall(r"\w+", query or "") if len(t) >= 4]
    pos = -1
    for t in termos:
        pos = txt.lower().find(t)
        if pos != -1: break
    
    # Se nenhum termo for encontrado, começa do início
    if pos == -1: pos = 0
    
    # Define a janela de extração
    ini, fim = max(0, pos - janela//2), min(len(txt), pos + janela//2)
    return txt[ini:fim]

def formatar_citacoes(docs_rel: List, query: str) -> List[Dict]:
    """Formata as citações de documentos relacionados."""
    cites, seen = [], set()
    for d in docs_rel:
        src = Path(d.metadata.get("source","")).name
        # Certifica-se de que a página é um int antes de adicionar 1
        page = int(d.metadata.get("page", 0)) + 1 
        key = (src, page)
        if key in seen:
            continue
        seen.add(key)
        cites.append({"documento": src, "pagina": page, "trecho": extrair_trecho(d.page_content, query)})
    return cites[:3] # Limita a 3 citações para evitar poluição