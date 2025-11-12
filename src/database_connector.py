"""
Módulo para conexão e extração de dados do banco MySQL.
"""

import mysql.connector
from mysql.connector import Error
import pandas as pd
from typing import Optional, Dict, Any
import logging
from config.database import DB_CONFIG, TABLES

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class DatabaseConnector:
    """Classe para gerenciar conexões com o banco de dados MySQL."""

    def __init__(self, config: Dict[str, Any] = None):
        """
        Inicializa o conector do banco de dados.

        Args:
            config: Dicionário com configurações de conexão. Se None, usa DB_CONFIG padrão.
        """
        self.config = config or DB_CONFIG
        self.connection = None

    def connect(self) -> bool:
        """
        Estabelece conexão com o banco de dados.

        Returns:
            bool: True se conectado com sucesso, False caso contrário.
        """
        try:
            self.connection = mysql.connector.connect(
                host=self.config['host'],
                user=self.config['user'],
                password=self.config['password'],
                database=self.config['database'],
                port=self.config['port']
            )

            if self.connection.is_connected():
                db_info = self.connection.get_server_info()
                logger.info(f"Conectado ao MySQL Server versão {db_info}")
                cursor = self.connection.cursor()
                cursor.execute("SELECT DATABASE();")
                record = cursor.fetchone()
                logger.info(f"Conectado ao banco de dados: {record[0]}")
                cursor.close()
                return True

        except Error as e:
            logger.error(f"Erro ao conectar ao MySQL: {e}")
            return False

    def disconnect(self):
        """Fecha a conexão com o banco de dados."""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            logger.info("Conexão com MySQL encerrada")

    def fetch_data(self, query: str) -> Optional[pd.DataFrame]:
        """
        Executa uma query e retorna os resultados como DataFrame.

        Args:
            query: Query SQL a ser executada.

        Returns:
            DataFrame com os resultados ou None em caso de erro.
        """
        try:
            if not self.connection or not self.connection.is_connected():
                logger.warning("Conexão não estabelecida. Tentando conectar...")
                if not self.connect():
                    return None

            df = pd.read_sql(query, self.connection)
            logger.info(f"Query executada com sucesso. {len(df)} registros retornados.")
            return df

        except Error as e:
            logger.error(f"Erro ao executar query: {e}")
            return None

    def get_table_info(self, table_name: str) -> Optional[pd.DataFrame]:
        """
        Retorna informações sobre as colunas de uma tabela.

        Args:
            table_name: Nome da tabela.

        Returns:
            DataFrame com informações das colunas.
        """
        query = f"DESCRIBE {table_name};"
        return self.fetch_data(query)

    def get_all_sensors_data(self, limit: Optional[int] = None) -> Optional[pd.DataFrame]:
        """
        Retorna todos os dados da tabela sensores_leituras.

        Args:
            limit: Número máximo de registros a retornar. Se None, retorna todos.

        Returns:
            DataFrame com os dados dos sensores.
        """
        query = f"SELECT * FROM {TABLES['sensores']}"
        if limit:
            query += f" LIMIT {limit}"

        return self.fetch_data(query)

    def get_sample_data(self, n: int = 5) -> Optional[pd.DataFrame]:
        """
        Retorna uma amostra dos dados.

        Args:
            n: Número de registros a retornar.

        Returns:
            DataFrame com amostra dos dados.
        """
        return self.get_all_sensors_data(limit=n)

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()


def main():
    """Função principal para testar a conexão."""
    logger.info("=== Testando conexão com banco de dados ===")

    with DatabaseConnector() as db:
        # Obter informações da tabela
        logger.info("\n=== Estrutura da tabela sensores_leituras ===")
        table_info = db.get_table_info(TABLES['sensores'])
        if table_info is not None:
            print(table_info.to_string())

        # Obter amostra dos dados
        logger.info("\n=== Amostra dos dados (5 primeiros registros) ===")
        sample = db.get_sample_data(5)
        if sample is not None:
            print(sample.to_string())
            print(f"\nTotal de colunas: {len(sample.columns)}")
            print(f"Colunas: {list(sample.columns)}")


if __name__ == "__main__":
    main()
