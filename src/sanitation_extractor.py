"""
Módulo de Extração de Dados de Ranking de Saneamento.

Este módulo extrai dados de PDFs do Ranking de Saneamento Básico no Brasil
e converte em formato estruturado (DataFrame) para análise e armazenamento.

Estrutura dos PDFs:
- 100 cidades brasileiras
- 24 indicadores de saneamento (ITA, IUA, ITE, IUE, ITR, etc.)
- Dados por ano (2021-2025)
"""

import re
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import pandas as pd
import fitz  # PyMuPDF
import numpy as np
from loguru import logger


class SanitationDataExtractor:
    """Extrator de dados de ranking de saneamento a partir de PDFs."""

    # Colunas esperadas no DataFrame final
    EXPECTED_COLUMNS = [
        'municipio', 'uf', 'ranking_geral', 'ranking_anterior', 'variacao_ranking',
        'prestador_agua', 'prestador_esgoto', 'populacao_total',
        'ITA', 'IUA', 'ITE', 'IUE', 'ITR',  # Indicadores principais
        'IITH', 'IIPH', 'IPF', 'IPD', 'IPL',  # Indicadores complementares
        'nota_total', 'ano'
    ]

    def __init__(self, pdf_path: Path):
        """
        Inicializa extrator.

        Args:
            pdf_path: Caminho para o arquivo PDF
        """
        self.pdf_path = Path(pdf_path)
        if not self.pdf_path.exists():
            raise FileNotFoundError(f"PDF não encontrado: {pdf_path}")

        self.ano = self._extract_year_from_filename()
        logger.info(f"Extrator inicializado para ano {self.ano}")

    def _extract_year_from_filename(self) -> int:
        """
        Extrai ano do nome do arquivo.

        Returns:
            Ano extraído (ex: 2025)
        """
        # Tenta encontrar ano no nome do arquivo
        match = re.search(r'(202[1-5])', self.pdf_path.name)
        if match:
            return int(match.group(1))

        # Se não encontrar, tenta extrair do conteúdo do PDF
        try:
            doc = fitz.open(self.pdf_path)
            first_page = doc[0].get_text()
            match = re.search(r'RANKING.*?(202[1-5])', first_page, re.IGNORECASE)
            if match:
                return int(match.group(1))
        except Exception as e:
            logger.warning(f"Erro ao extrair ano do PDF: {e}")

        # Default: 2025 (mais recente)
        logger.warning("Ano não encontrado no nome ou conteúdo, usando 2025 como padrão")
        return 2025

    def extract_table_from_pdf(self) -> pd.DataFrame:
        """
        Extrai tabela completa do PDF.

        Returns:
            DataFrame com dados estruturados
        """
        logger.info(f"Extraindo dados de: {self.pdf_path.name}")

        try:
            doc = fitz.open(self.pdf_path)
            all_data = []

            # Processar cada página
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()

                # Extrair linhas da tabela
                rows = self._parse_table_rows(text)
                all_data.extend(rows)

            doc.close()

            # Criar DataFrame
            if not all_data:
                logger.warning("Nenhum dado extraído do PDF")
                return pd.DataFrame(columns=self.EXPECTED_COLUMNS)

            df = pd.DataFrame(all_data)

            # Adicionar ano
            df['ano'] = self.ano

            # Validar e limpar
            df = self._clean_dataframe(df)

            logger.info(f"✅ Extraídos {len(df)} registros do ano {self.ano}")
            return df

        except Exception as e:
            logger.error(f"Erro ao extrair dados do PDF: {e}")
            raise

    def _parse_table_rows(self, text: str) -> List[Dict]:
        """
        Parseia linhas da tabela a partir do texto extraído.

        Args:
            text: Texto extraído da página do PDF

        Returns:
            Lista de dicionários com dados de cada cidade
        """
        rows = []

        # Split em linhas
        lines = text.split('\n')

        # Padrão para detectar início de linha de dados
        # Formato: Município UF Ranking_2025 Ranking_2024 ...
        # Exemplo: "Campinas SP 1 3 2 SANASA SANASA 1.139.047 99,69 10,00 ..."

        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue

            # Tentar extrair dados estruturados
            row_data = self._extract_row_data(line, lines[i:i+3])  # Considerar próximas 2 linhas para contexto

            if row_data:
                rows.append(row_data)

        return rows

    def _extract_row_data(self, line: str, context_lines: List[str]) -> Optional[Dict]:
        """
        Extrai dados estruturados de uma linha.

        Args:
            line: Linha principal
            context_lines: Linhas de contexto (para casos multilinha)

        Returns:
            Dicionário com dados extraídos ou None
        """
        # Pattern para linha de dados
        # Cidades podem ter espaços (ex: "São Paulo", "Rio de Janeiro")
        # Primeiro, tentar identificar se é uma linha de dados válida

        # Deve conter UF (2 letras maiúsculas) e números
        if not re.search(r'\b[A-Z]{2}\b', line):
            return None

        # Tentar extrair componentes
        parts = line.split()

        if len(parts) < 10:  # Mínimo de campos esperados
            return None

        try:
            # Estratégia: encontrar UF primeiro (2 letras maiúsculas isoladas)
            uf_idx = None
            for idx, part in enumerate(parts):
                if re.match(r'^[A-Z]{2}$', part):
                    uf_idx = idx
                    break

            if uf_idx is None:
                return None

            # Município é tudo antes da UF
            municipio = ' '.join(parts[:uf_idx])
            uf = parts[uf_idx]

            # Após UF: ranking_2025, ranking_2024, variacao, prestadores, população, indicadores
            after_uf = parts[uf_idx + 1:]

            if len(after_uf) < 20:  # Precisa ter vários indicadores
                return None

            # Extrair rankings (primeiros 3 números após UF)
            ranking_geral = self._safe_int(after_uf[0])
            ranking_anterior = self._safe_int(after_uf[1])
            variacao_ranking = self._safe_int(after_uf[2])

            # Prestadores (texto, pular)
            prestador_agua_idx = 3
            prestador_esgoto_idx = 4

            # Encontrar população (número grande, geralmente > 100000)
            pop_idx = None
            for idx in range(5, min(8, len(after_uf))):
                val = self._parse_number(after_uf[idx])
                if val and val > 50000:  # População mínima esperada
                    pop_idx = idx
                    break

            if pop_idx is None:
                # Tentar com ponto como separador de milhares
                for idx in range(5, min(8, len(after_uf))):
                    if '.' in after_uf[idx] and after_uf[idx].replace('.', '').isdigit():
                        pop_idx = idx
                        break

            if pop_idx is None:
                return None

            populacao_total = self._parse_number(after_uf[pop_idx])

            # Após população: ITA (%), ITA (Nota), IUA (%), IUA (Nota), ...
            # Padrão: valor %, nota, valor %, nota, ...
            indicators_start = pop_idx + 1

            # Extrair indicadores (pegar apenas valores %, não notas)
            # ITA, IUA, ITE, IUE, ITR - cada um tem % e Nota
            # Depois: IITH (R$), IIPH (R$), IPF (%), IPD (%), IPL (L/lig./dia)

            indicators = {}

            # Tentar extrair valores dos principais indicadores
            # Como o parsing de texto puro é complexo, vamos usar regex
            # para extrair pares de número + "," + número (formato brasileiro)

            # Regex para capturar percentuais (formato: 99,69)
            percentages = re.findall(r'(\d{1,3}[\.,]\d{1,2})', line)

            # Os primeiros valores após população devem ser os indicadores
            if len(percentages) >= 5:
                indicators['ITA'] = self._parse_number(percentages[0])
                indicators['IUA'] = self._parse_number(percentages[2])  # Pular nota
                indicators['ITE'] = self._parse_number(percentages[4])
                indicators['IUE'] = self._parse_number(percentages[6])
                indicators['ITR'] = self._parse_number(percentages[8])

            # Extrair IITH e IIPH (valores em R$)
            # Extrair IPF, IPD, IPL (percentuais e litros)
            # Nota total (último valor)

            # Para simplificar, vamos extrair apenas os principais
            # Nota total geralmente é o último valor decimal
            nota_total = None
            for val in reversed(percentages):
                parsed = self._parse_number(val)
                if parsed and 0 <= parsed <= 10:  # Nota entre 0 e 10
                    nota_total = parsed
                    break

            row = {
                'municipio': municipio,
                'uf': uf,
                'ranking_geral': ranking_geral,
                'ranking_anterior': ranking_anterior,
                'variacao_ranking': variacao_ranking,
                'prestador_agua': after_uf[prestador_agua_idx] if prestador_agua_idx < len(after_uf) else None,
                'prestador_esgoto': after_uf[prestador_esgoto_idx] if prestador_esgoto_idx < len(after_uf) else None,
                'populacao_total': populacao_total,
                **indicators,
                'nota_total': nota_total
            }

            return row

        except Exception as e:
            # Falha silenciosa, linha não é dado válido
            return None

    def _safe_int(self, value: str) -> Optional[int]:
        """Converte string para int, retorna None se falhar."""
        try:
            # Remover caracteres não numéricos (exceto -)
            cleaned = re.sub(r'[^\d-]', '', value)
            return int(cleaned) if cleaned else None
        except (ValueError, AttributeError):
            return None

    def _parse_number(self, value: str) -> Optional[float]:
        """
        Parseia número no formato brasileiro (vírgula como decimal).

        Args:
            value: String com número (ex: "1.234,56" ou "99,69")

        Returns:
            Float parseado ou None
        """
        try:
            if not value:
                return None

            # Remover espaços
            value = str(value).strip()

            # Substituir vírgula por ponto (formato BR -> US)
            value = value.replace('.', '')  # Remover separador de milhares
            value = value.replace(',', '.')  # Converter decimal

            # Remover caracteres não numéricos (exceto . e -)
            value = re.sub(r'[^\d.\-]', '', value)

            if not value or value == '.':
                return None

            return float(value)
        except (ValueError, AttributeError):
            return None

    def _clean_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Limpa e valida DataFrame.

        Args:
            df: DataFrame bruto

        Returns:
            DataFrame limpo
        """
        # Remover linhas sem município ou UF
        df = df[df['municipio'].notna() & df['uf'].notna()].copy()

        # Remover duplicatas
        df = df.drop_duplicates(subset=['municipio', 'uf'], keep='first')

        # Converter tipos
        numeric_columns = ['ranking_geral', 'ranking_anterior', 'variacao_ranking',
                          'populacao_total', 'ITA', 'IUA', 'ITE', 'IUE', 'ITR', 'nota_total']

        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

        # Ordenar por ranking
        df = df.sort_values('ranking_geral').reset_index(drop=True)

        return df

    def extract_with_tabula_fallback(self) -> pd.DataFrame:
        """
        Método alternativo usando extração tabular do PDF.

        Usa uma abordagem mais robusta extraindo diretamente
        as tabelas estruturadas do PDF.

        Returns:
            DataFrame com dados extraídos
        """
        logger.info("Tentando extração com método tabular...")

        try:
            import tabula

            # Extrair todas as tabelas do PDF
            tables = tabula.read_pdf(
                str(self.pdf_path),
                pages='all',
                multiple_tables=True,
                pandas_options={'header': None}
            )

            if not tables:
                logger.warning("Nenhuma tabela encontrada")
                return self.extract_table_from_pdf()  # Fallback para método manual

            # Concatenar todas as tabelas
            df = pd.concat(tables, ignore_index=True)

            # Processar colunas (primeira linha pode ser header)
            # ... processamento adicional ...

            df['ano'] = self.ano

            return df

        except ImportError:
            logger.warning("tabula-py não instalado, usando método manual")
            return self.extract_table_from_pdf()
        except Exception as e:
            logger.error(f"Erro na extração tabular: {e}")
            return self.extract_table_from_pdf()


def extract_all_years(data_dir: Path = Path("data/ranking_saneamento")) -> pd.DataFrame:
    """
    Extrai dados de todos os PDFs de ranking disponíveis.

    Args:
        data_dir: Diretório com PDFs de ranking

    Returns:
        DataFrame consolidado com todos os anos
    """
    data_dir = Path(data_dir)

    if not data_dir.exists():
        raise FileNotFoundError(f"Diretório não encontrado: {data_dir}")

    # Encontrar todos os PDFs
    pdf_files = list(data_dir.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(f"Nenhum PDF encontrado em: {data_dir}")

    logger.info(f"Encontrados {len(pdf_files)} PDFs para processar")

    all_dataframes = []

    for pdf_path in sorted(pdf_files):
        try:
            logger.info(f"\n{'='*60}")
            logger.info(f"Processando: {pdf_path.name}")
            logger.info(f"{'='*60}")

            extractor = SanitationDataExtractor(pdf_path)
            df = extractor.extract_table_from_pdf()

            if not df.empty:
                all_dataframes.append(df)
                logger.info(f"✅ {len(df)} registros extraídos de {pdf_path.name}")
            else:
                logger.warning(f"⚠️  Nenhum dado extraído de {pdf_path.name}")

        except Exception as e:
            logger.error(f"❌ Erro ao processar {pdf_path.name}: {e}")
            continue

    if not all_dataframes:
        raise ValueError("Nenhum dado foi extraído de nenhum PDF")

    # Consolidar todos os anos
    df_consolidated = pd.concat(all_dataframes, ignore_index=True)

    logger.info(f"\n{'='*60}")
    logger.info(f"RESUMO DA EXTRAÇÃO")
    logger.info(f"{'='*60}")
    logger.info(f"Total de registros: {len(df_consolidated)}")
    logger.info(f"Anos disponíveis: {sorted(df_consolidated['ano'].unique())}")
    logger.info(f"Cidades únicas: {df_consolidated['municipio'].nunique()}")
    logger.info(f"Estados: {sorted(df_consolidated['uf'].unique())}")

    return df_consolidated


def validate_sanitation_data(df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """
    Valida qualidade dos dados extraídos.

    Args:
        df: DataFrame com dados de saneamento

    Returns:
        Tupla (validação_passou, lista_de_problemas)
    """
    issues = []

    # 1. Verificar colunas obrigatórias
    required_cols = ['municipio', 'uf', 'ranking_geral', 'ano']
    missing_cols = [col for col in required_cols if col not in df.columns]
    if missing_cols:
        issues.append(f"Colunas faltando: {missing_cols}")

    # 2. Verificar valores nulos críticos
    for col in ['municipio', 'uf', 'ranking_geral']:
        if col in df.columns:
            null_count = df[col].isnull().sum()
            if null_count > 0:
                issues.append(f"{col} tem {null_count} valores nulos")

    # 3. Verificar range de indicadores (0-100%)
    indicator_cols = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR']
    for col in indicator_cols:
        if col in df.columns:
            invalid = df[(df[col] < 0) | (df[col] > 100)][col]
            if len(invalid) > 0:
                issues.append(f"{col} tem {len(invalid)} valores fora do range [0, 100]")

    # 4. Verificar anos esperados
    expected_years = {2021, 2022, 2023, 2024, 2025}
    if 'ano' in df.columns:
        invalid_years = set(df['ano'].unique()) - expected_years
        if invalid_years:
            issues.append(f"Anos inesperados: {invalid_years}")

    # 5. Verificar quantidade de cidades por ano
    if 'ano' in df.columns:
        cities_per_year = df.groupby('ano').size()
        for year, count in cities_per_year.items():
            if count != 100:
                issues.append(f"Ano {year} tem {count} cidades (esperado: 100)")

    # 6. Verificar duplicatas
    if 'municipio' in df.columns and 'ano' in df.columns:
        duplicates = df[df.duplicated(subset=['municipio', 'uf', 'ano'], keep=False)]
        if len(duplicates) > 0:
            issues.append(f"{len(duplicates)} registros duplicados encontrados")

    validation_passed = len(issues) == 0

    return validation_passed, issues


if __name__ == "__main__":
    """Teste do extrator."""

    # Configurar logger
    logger.add("logs/sanitation_extraction.log", rotation="10 MB")

    try:
        # Extrair dados de todos os anos
        df = extract_all_years()

        # Validar
        valid, issues = validate_sanitation_data(df)

        if valid:
            logger.info("\n✅ VALIDAÇÃO PASSOU - Dados estão corretos!")
        else:
            logger.warning(f"\n⚠️  VALIDAÇÃO FALHOU - {len(issues)} problemas encontrados:")
            for issue in issues:
                logger.warning(f"  - {issue}")

        # Salvar CSV
        output_path = Path("data/ranking_saneamento/processed/ranking_complete.csv")
        output_path.parent.mkdir(parents=True, exist_ok=True)

        df.to_csv(output_path, index=False, encoding='utf-8')
        logger.info(f"\n💾 Dados salvos em: {output_path}")

        # Mostrar preview
        logger.info("\n📊 PREVIEW DOS DADOS:")
        print(df.head(10).to_string())

        logger.info("\n📈 ESTATÍSTICAS:")
        print(df[['ITA', 'IUA', 'ITE', 'IUE', 'ITR']].describe())

    except Exception as e:
        logger.error(f"\n❌ ERRO: {e}")
        raise
