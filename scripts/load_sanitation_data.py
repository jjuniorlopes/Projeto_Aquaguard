"""
Script para carregar dados de ranking de saneamento no MySQL.

Este script:
1. Lê dados do CSV processado
2. Conecta ao MySQL
3. Cria a tabela (se não existir)
4. Carrega os dados
5. Valida a carga
"""

import pandas as pd
from pathlib import Path
import sys
from sqlalchemy import create_engine, text
import streamlit as st

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src.database_llm import get_sql_engine


def create_table_if_not_exists(engine):
    """
    Cria tabela ranking_saneamento se não existir.

    Args:
        engine: SQLAlchemy engine
    """
    print("Verificando se tabela ranking_saneamento existe...")

    # Ler script SQL
    sql_file = Path(__file__).parent.parent / "database/migrations/001_create_ranking_saneamento.sql"

    if not sql_file.exists():
        raise FileNotFoundError(f"Migration SQL não encontrada: {sql_file}")

    with open(sql_file, 'r', encoding='utf-8') as f:
        sql_script = f.read()

    # Executar script (dividir por statements)
    with engine.connect() as conn:
        # Dividir por ; mas pular comentários e CREATE VIEW (que tem ; dentro)
        statements = []
        current_statement = ""
        in_view = False

        for line in sql_script.split('\n'):
            line_stripped = line.strip()

            # Pular comentários
            if line_stripped.startswith('--') or not line_stripped:
                continue

            # Detectar CREATE VIEW
            if 'CREATE' in line_stripped.upper() and 'VIEW' in line_stripped.upper():
                in_view = True

            current_statement += line + "\n"

            # Fim do statement
            if ';' in line and not in_view:
                statements.append(current_statement)
                current_statement = ""
            elif in_view and line_stripped.endswith(';'):
                statements.append(current_statement)
                current_statement = ""
                in_view = False

        # Executar cada statement
        for i, stmt in enumerate(statements):
            stmt = stmt.strip()
            if not stmt or stmt.startswith('--'):
                continue

            try:
                # Pular INSERT ON DUPLICATE KEY UPDATE (vamos carregar via pandas)
                if 'INSERT INTO ranking_saneamento' in stmt:
                    continue

                # Pular SELECT de verificação
                if stmt.upper().startswith('SELECT'):
                    continue

                print(f"Executando statement {i+1}/{len(statements)}...")
                conn.execute(text(stmt))
                conn.commit()

            except Exception as e:
                # Tabela já existe é ok
                if 'already exists' in str(e).lower() or 'duplicate' in str(e).lower():
                    print(f"  ⚠️  Objeto já existe (ok): {str(e)[:100]}")
                else:
                    print(f"  ❌ Erro: {e}")

    print("✅ Tabela verificada/criada com sucesso")


def load_csv_to_mysql(csv_path: Path, engine, if_exists='append'):
    """
    Carrega dados do CSV para o MySQL.

    Args:
        csv_path: Caminho do arquivo CSV
        engine: SQLAlchemy engine
        if_exists: 'replace', 'append', ou 'fail'
    """
    print(f"\nCarregando dados de: {csv_path}")

    # Ler CSV
    df = pd.read_csv(csv_path)
    print(f"  📄 {len(df)} registros lidos do CSV")

    # Validar colunas
    required_cols = ['municipio', 'uf', 'ano']
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"Colunas obrigatórias faltando no CSV: {missing}")

    # Garantir tipos corretos
    if 'ano' in df.columns:
        df['ano'] = df['ano'].astype(int)

    if 'ranking_geral' in df.columns:
        df['ranking_geral'] = pd.to_numeric(df['ranking_geral'], errors='coerce').astype('Int64')

    # Converter colunas de indicadores para float
    indicator_cols = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR', 'IITH', 'IIPH', 'IPF', 'IPD', 'IPL',
                     'ICA', 'IQA', 'IAT', 'IHI', 'ITH', 'IPA',
                     'ICE', 'IET', 'ICO', 'IAE', 'ILI', 'IPE', 'IEF', 'ISA',
                     'nota_total']

    for col in indicator_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Remover colunas que não existem na tabela
    # (pandas.to_sql vai falhar se tiver colunas extras)
    table_columns = [
        'municipio', 'uf', 'ano', 'ranking_geral', 'ranking_anterior', 'variacao_ranking',
        'prestador_agua', 'prestador_esgoto', 'populacao_total',
        'ITA', 'IUA', 'ICA', 'IQA', 'IAT', 'IHI', 'ITH', 'IPA', 'IPD', 'IPL',
        'ITE', 'IUE', 'ICE', 'ITR', 'IET', 'ICO', 'IAE', 'ILI', 'IPE', 'IEF',
        'IITH', 'IIPH', 'IPF', 'ISA',
        'nota_total'
    ]

    # Manter apenas colunas que existem no DataFrame E na tabela
    df_filtered = df[[col for col in table_columns if col in df.columns]].copy()

    print(f"  📊 Colunas a serem carregadas: {len(df_filtered.columns)}")

    # Carregar no MySQL
    try:
        rows_inserted = df_filtered.to_sql(
            name='ranking_saneamento',
            con=engine,
            if_exists=if_exists,
            index=False,
            method='multi',
            chunksize=1000
        )

        print(f"  ✅ {len(df_filtered)} registros carregados com sucesso")
        return len(df_filtered)

    except Exception as e:
        print(f"  ❌ Erro ao carregar dados: {e}")
        raise


def validate_load(engine):
    """
    Valida dados carregados.

    Args:
        engine: SQLAlchemy engine
    """
    print("\n" + "="*60)
    print("VALIDANDO DADOS CARREGADOS")
    print("="*60)

    with engine.connect() as conn:
        # Total de registros
        result = conn.execute(text("SELECT COUNT(*) as total FROM ranking_saneamento"))
        total = result.fetchone()[0]
        print(f"✅ Total de registros: {total}")

        # Registros por ano
        result = conn.execute(text("""
            SELECT ano, COUNT(*) as total
            FROM ranking_saneamento
            GROUP BY ano
            ORDER BY ano
        """))
        print("\n📅 Registros por ano:")
        for row in result:
            print(f"  {row.ano}: {row.total} cidades")

        # Top 10 cidades
        result = conn.execute(text("""
            SELECT ranking_geral, municipio, uf, ITA, ITE, nota_total
            FROM ranking_saneamento
            WHERE ano = (SELECT MAX(ano) FROM ranking_saneamento)
            ORDER BY ranking_geral
            LIMIT 10
        """))
        print("\n🏆 Top 10 Cidades (Ano Mais Recente):")
        print(f"{'Rank':<6}{'Município':<30}{'UF':<4}{'ITA':<8}{'ITE':<8}{'Nota':<6}")
        print("-" * 62)
        for row in result:
            print(f"{row.ranking_geral:<6}{row.municipio:<30}{row.uf:<4}"
                  f"{row.ITA if row.ITA else 'N/A':<8.2f}"
                  f"{row.ITE if row.ITE else 'N/A':<8.2f}"
                  f"{row.nota_total if row.nota_total else 'N/A':<6.2f}")

        # Estatísticas dos indicadores
        result = conn.execute(text("""
            SELECT
                AVG(ITA) as ita_medio,
                AVG(ITE) as ite_medio,
                AVG(IUE) as iue_medio,
                AVG(ITR) as itr_medio,
                AVG(nota_total) as nota_media
            FROM ranking_saneamento
            WHERE ano = (SELECT MAX(ano) FROM ranking_saneamento)
        """))
        row = result.fetchone()
        print("\n📊 Estatísticas (Ano Mais Recente):")
        print(f"  ITA médio: {row.ita_medio:.2f}%")
        print(f"  ITE médio: {row.ite_medio:.2f}%")
        print(f"  IUE médio: {row.iue_medio:.2f}%")
        print(f"  ITR médio: {row.itr_medio:.2f}%")
        print(f"  Nota média: {row.nota_media:.2f}")


def main():
    """Função principal."""
    print("="*60)
    print("SCRIPT DE CARGA - RANKING DE SANEAMENTO")
    print("="*60)

    try:
        # 1. Conectar ao MySQL
        print("\n1. Conectando ao MySQL...")
        engine = get_sql_engine()
        print("  ✅ Conexão estabelecida")

        # 2. Criar tabela
        print("\n2. Criando/verificando tabela...")
        create_table_if_not_exists(engine)

        # 3. Carregar dados
        print("\n3. Carregando dados...")

        # Procurar CSV processado
        csv_path = Path("data/ranking_saneamento/processed/ranking_2025_sample.csv")

        if not csv_path.exists():
            print(f"  ⚠️  CSV não encontrado: {csv_path}")
            print("  💡 Execute primeiro: poetry run python scripts/extract_sanitation_manual.py")
            return

        # Carregar (append para não sobrescrever dados existentes)
        rows_loaded = load_csv_to_mysql(csv_path, engine, if_exists='append')

        # 4. Validar
        print("\n4. Validando carga...")
        validate_load(engine)

        print("\n" + "="*60)
        print("✅ CARGA CONCLUÍDA COM SUCESSO!")
        print("="*60)

        print("\n📝 Próximos passos:")
        print("  1. Verificar dados no MySQL")
        print("  2. Testar query de join com sensores")
        print("  3. Criar features derivadas")
        print("  4. Treinar modelos de ML")

    except Exception as e:
        print(f"\n❌ ERRO: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
