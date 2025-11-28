"""
Módulo principal do projeto AquaGuard - Machine Learning e Ciência de Dados.
"""

__version__ = '0.1.0'

# Database connectors
from src.database_connector import DatabaseConnector
from src.database_llm import get_sql_engine, get_table_names, load_data_from_mysql

# Machine Learning models
from src.ml_models import (
    train_and_evaluate_regressor,
    train_and_evaluate_classifier,
    make_regression_prediction,
    make_classification_prediction
)

# LLM Agent and RAG
from src.llm_agent import (
    initialize_sql_agent,
    run_agent_query,
    load_and_process_documents,
    setup_rag_chain,
    get_embeddings_model
)

# Utilities
from src.utils import (
    preprocess_data,
    create_engineering_features,
    plot_histograms,
    plot_boxplots,
    plot_correlation_heatmap,
    plot_time_series,
    formatar_citacoes,
    extrair_trecho,
    load_merged_data,
    create_sanitation_features,
    get_correlation_matrix,
    analyze_sanitation_impact
)

__all__ = [
    # Version
    '__version__',
    # Database
    'DatabaseConnector',
    'get_sql_engine',
    'get_table_names',
    'load_data_from_mysql',
    # ML Models
    'train_and_evaluate_regressor',
    'train_and_evaluate_classifier',
    'make_regression_prediction',
    'make_classification_prediction',
    # LLM Agent
    'initialize_sql_agent',
    'run_agent_query',
    'load_and_process_documents',
    'setup_rag_chain',
    'get_embeddings_model',
    # Utilities
    'preprocess_data',
    'create_engineering_features',
    'plot_histograms',
    'plot_boxplots',
    'plot_correlation_heatmap',
    'plot_time_series',
    'formatar_citacoes',
    'extrair_trecho',
    'load_merged_data',
    'create_sanitation_features',
    'get_correlation_matrix',
    'analyze_sanitation_impact',
]
