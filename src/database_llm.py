# src/database.py
# Conexão MySQL e Carregamento de Dados

import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
import os
import mysql.connector # Garantindo que a biblioteca do conector está sendo usada

# --- Leitura Segura de Secrets ---

def get_db_connection_url():
    """Constrói a URL de conexão ao MySQL usando os secrets do Streamlit ou credenciais padrão."""
    try:
        # Tenta obter a string completa (ideal para debug e fácil configuração)
        full_string = st.secrets.get("DB_CONNECTION_STRING")
        if full_string:
            # Assume que a string completa foi definida corretamente no secrets.toml
            return full_string

        # Constrói a string a partir dos componentes do secrets.toml
        host = st.secrets["mysql"]["host"]
        user = st.secrets["mysql"]["user"]
        password = st.secrets["mysql"]["password"]
        database = st.secrets["mysql"]["database"]

        # Formato de URL de conexão do SQLAlchemy
        # Usa 'mysql+mysqlconnector' para garantir que o driver correto seja utilizado
        return f"mysql+mysqlconnector://{user}:{password}@{host}:3306/{database}"

    except (KeyError, FileNotFoundError, AttributeError):
        # Fallback para credenciais padrão se secrets.toml não estiver configurado
        # CREDENCIAIS PADRÃO DO PROJETO AQUAGUARD
        host = "rhmysqlsrv02.redehost.com.br"
        user = "aquagard"
        password = "Aqu4guard*"
        database = "aquagard"

        return f"mysql+mysqlconnector://{user}:{password}@{host}:3306/{database}"

# Constrói e retorna o motor de conexão (com correções de resiliência)
@st.cache_resource(ttl=3600) # Cache o engine por 1 hora
def get_sql_engine():
    """
    Retorna o motor (Engine) do SQLAlchemy, configurado para resiliência de conexão.
    - pool_pre_ping=True: Verifica se a conexão está viva antes de usá-la.
    - pool_recycle=3600: Força a reconexão após 1 hora para evitar timeout do servidor.
    - connect_timeout=30: Aumenta o timeout para estabelecer a conexão inicial.
    """
    db_url = get_db_connection_url()
    if db_url:
        try:
            # Criação do Engine com parâmetros de resiliência e o driver 'mysqlconnector'
            engine = create_engine(
                db_url,
                pool_pre_ping=True,
                pool_recycle=3600,
                connect_args={
                    'connect_timeout': 30, # 30 segundos de timeout de conexão
                }
            )
            return engine
        except Exception as e:
            st.error(f"Erro ao criar o motor SQL: {e}")
            return None
    return None

def get_table_names():
    """Retorna os nomes das tabelas (incluindo as três novas) definidos nos secrets."""
    # Retorna uma lista de strings para `include_tables` na LangChain
    return [st.secrets.get("TABLE_SENSORES", "sensores_leituras")]


# **MODIFICAÇÃO AQUI: ADICIONANDO O CACHE DE DADOS**
@st.cache_data(ttl=3600) # Cache os dados por 1 hora
# Função para carregar dados do MySQL para DataFrame (Usado no Dashboard)
def load_data_from_mysql(table_name):
    """Carrega todos os dados de uma tabela específica para um DataFrame, aplicando conversões de tipo."""
    engine = get_sql_engine()
    if engine:
        try:
            # Consulta SQL para carregar a tabela
            query = f"SELECT * FROM {table_name}"
            
            # Usando pd.read_sql para carregar dados
            df = pd.read_sql(query, engine)
            
            # --- Conversão de Tipos para Análise (Garante Integridade) ---
            if 'DATA_REGISTRO' in df.columns:
                df['DATA_REGISTRO'] = pd.to_datetime(df['DATA_REGISTRO'], errors='coerce')
            
            # Colunas de valor, forçamos para numérico
            if 'TEMPERATURA' in df.columns:
                df['TEMPERATURA'] = pd.to_numeric(df['TEMPERATURA'], errors='coerce')
            if 'PH' in df.columns:
                df['PH'] = pd.to_numeric(df['PH'], errors='coerce')
            if 'H2S' in df.columns:
                # Cria uma coluna numérica para a H2S a partir da coluna 'H2S'
                df['H2S'] = pd.to_numeric(df['H2S'].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)
            if 'VEL_VENTO' in df.columns:
                # Cria uma coluna numérica para a velocidade do vento a partir da coluna 'VEL_VENTO'
                df['VEL_VENTO'] = pd.to_numeric(df['VEL_VENTO'].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)            
            if 'PAS' in df.columns:
                # Cria uma coluna numérica para PAS a partir da coluna 'PAS'
                df['PAS'] = pd.to_numeric(df['PAS'].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)
            if 'PAD' in df.columns:
                # Cria uma coluna numérica para PAD a partir da coluna 'PAD'
                df['PAD'] = pd.to_numeric(df['PAD'].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)                  
            if 'OD_SAT' in df.columns:
                # Cria uma coluna numérica para Oxigênio Dissolvido (% de saturação) a partir da coluna 'OD_SAT'
                df['OD_SAT'] = pd.to_numeric(df['OD_SAT'].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)    
            if 'OD_MGL' in df.columns:
                # Cria uma coluna numérica para Oxigênio Dissolvido (mg por litro) a partir da coluna 'OD_MGL'
                df['OD_MGL'] = pd.to_numeric(df['OD_MGL'].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)    
    
            return df
        except Exception as e:
            st.error(f"Erro ao carregar dados da tabela {table_name}: {e}")
            return pd.DataFrame()
    return pd.DataFrame()