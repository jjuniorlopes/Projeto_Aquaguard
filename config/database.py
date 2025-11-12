"""
Configuração de conexão com o banco de dados MySQL.
"""

import os
from typing import Dict

# Configurações do banco de dados
DB_CONFIG: Dict[str, str] = {
    'host': 'rhmysqlsrv02.redehost.com.br',
    'user': 'aquagard',
    'password': 'Aqu4guard*',
    'database': 'aquagard',
    'port': 3306
}

# Tabelas disponíveis
TABLES = {
    'sensores': 'sensores_leituras'
}
