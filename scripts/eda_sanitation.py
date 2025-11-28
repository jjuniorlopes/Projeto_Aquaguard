"""
Script de Análise Exploratória de Dados (EDA) - Ranking de Saneamento.

Este script gera análises e visualizações para entender:
1. Distribuições dos indicadores de saneamento
2. Correlações entre saneamento e qualidade da água
3. Comparações entre cidades e estados
4. Identificação de outliers
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src import (
    get_sql_engine,
    load_merged_data,
    create_sanitation_features,
    get_correlation_matrix,
    analyze_sanitation_impact
)

# Configurar estilo dos gráficos
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['font.size'] = 10

# Diretório de saída
OUTPUT_DIR = Path("reports/figures")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def print_section(title):
    """Imprime seção formatada."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def load_data():
    """Carrega dados de saneamento processados."""
    print_section("1. CARREGANDO DADOS")

    # Tentar carregar do CSV primeiro (mais rápido)
    csv_path = Path("data/ranking_saneamento/processed/ranking_2025_sample.csv")

    if csv_path.exists():
        print(f"Carregando de: {csv_path}")
        df = pd.read_csv(csv_path)
        print(f"✅ {len(df)} registros carregados do CSV")
        return df
    else:
        print("⚠️  CSV não encontrado, tentando carregar do MySQL...")
        try:
            engine = get_sql_engine()
            df = load_merged_data(engine)
            print(f"✅ {len(df)} registros carregados do MySQL")
            return df
        except Exception as e:
            print(f"❌ Erro ao carregar dados: {e}")
            print("\n💡 Dica: Execute primeiro:")
            print("   poetry run python scripts/extract_sanitation_manual.py")
            sys.exit(1)


def descriptive_statistics(df):
    """Gera estatísticas descritivas."""
    print_section("2. ESTATÍSTICAS DESCRITIVAS")

    # Indicadores principais
    indicators = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR']
    available = [col for col in indicators if col in df.columns]

    if not available:
        print("⚠️  Nenhum indicador de saneamento encontrado")
        return

    print("📊 Estatísticas dos Indicadores de Saneamento:")
    stats = df[available].describe()
    print(stats.round(2))

    # Distribuição por categoria
    if 'ITA' in df.columns:
        print("\n📈 Distribuição de Cidades por Nível de ITA:")
        ita_bins = pd.cut(df['ITA'], bins=[0, 50, 80, 100], labels=['Crítico (<50)', 'Regular (50-80)', 'Bom (>80)'])
        print(ita_bins.value_counts().sort_index())

    # Por estado
    if 'uf' in df.columns:
        print("\n🗺️  Distribuição por Estado:")
        print(df['uf'].value_counts())


def correlation_analysis(df):
    """Análise de correlação entre indicadores."""
    print_section("3. ANÁLISE DE CORRELAÇÃO")

    # Criar features derivadas
    df_enhanced = create_sanitation_features(df)

    # Calcular correlações
    print("Calculando correlações...")

    # Indicadores de saneamento
    sanitation_cols = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR']
    sanitation_cols = [col for col in sanitation_cols if col in df_enhanced.columns]

    if len(sanitation_cols) < 2:
        print("⚠️  Dados insuficientes para análise de correlação")
        return df_enhanced

    # Matriz de correlação entre indicadores
    corr_sanitation = df_enhanced[sanitation_cols].corr()

    print("\n📊 Correlação entre Indicadores de Saneamento:")
    print(corr_sanitation.round(2))

    # Visualizar matriz de correlação
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr_sanitation, annot=True, cmap='RdYlGn', center=0,
                vmin=-1, vmax=1, square=True, linewidths=1)
    plt.title('Matriz de Correlação - Indicadores de Saneamento', fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'correlation_sanitation_indicators.png', dpi=300, bbox_inches='tight')
    print(f"💾 Salvo: {OUTPUT_DIR / 'correlation_sanitation_indicators.png'}")
    plt.close()

    return df_enhanced


def distribution_plots(df):
    """Gera plots de distribuição dos indicadores."""
    print_section("4. DISTRIBUIÇÃO DOS INDICADORES")

    indicators = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR']
    available = [col for col in indicators if col in df.columns]

    if not available:
        print("⚠️  Nenhum indicador disponível para plotar")
        return

    # Criar grid de subplots
    n_indicators = len(available)
    n_cols = 3
    n_rows = (n_indicators + n_cols - 1) // n_cols

    fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5 * n_rows))
    axes = axes.flatten() if n_indicators > 1 else [axes]

    for idx, indicator in enumerate(available):
        ax = axes[idx]

        # Histograma + KDE
        df[indicator].hist(bins=20, alpha=0.6, color='skyblue', edgecolor='black', ax=ax)
        df[indicator].plot(kind='kde', secondary_y=True, ax=ax, color='red', linewidth=2)

        # Estatísticas
        mean_val = df[indicator].mean()
        median_val = df[indicator].median()

        ax.axvline(mean_val, color='green', linestyle='--', linewidth=2, label=f'Média: {mean_val:.2f}')
        ax.axvline(median_val, color='orange', linestyle='--', linewidth=2, label=f'Mediana: {median_val:.2f}')

        ax.set_title(f'Distribuição de {indicator}', fontsize=12, fontweight='bold')
        ax.set_xlabel(f'{indicator} (%)', fontsize=10)
        ax.set_ylabel('Frequência', fontsize=10)
        ax.legend(loc='upper left')
        ax.grid(True, alpha=0.3)

    # Remover subplots vazios
    for idx in range(len(available), len(axes)):
        fig.delaxes(axes[idx])

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'distribution_indicators.png', dpi=300, bbox_inches='tight')
    print(f"💾 Salvo: {OUTPUT_DIR / 'distribution_indicators.png'}")
    plt.close()


def boxplot_comparison(df):
    """Boxplots comparando indicadores."""
    print_section("5. COMPARAÇÃO ENTRE INDICADORES (BOXPLOTS)")

    indicators = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR']
    available = [col for col in indicators if col in df.columns]

    if not available:
        print("⚠️  Nenhum indicador disponível")
        return

    # Preparar dados para boxplot
    df_melted = df[available].melt(var_name='Indicador', value_name='Valor (%)')

    plt.figure(figsize=(12, 6))
    sns.boxplot(data=df_melted, x='Indicador', y='Valor (%)', palette='Set2')
    sns.swarmplot(data=df_melted, x='Indicador', y='Valor (%)', color='black', alpha=0.4, size=3)

    plt.title('Comparação de Indicadores de Saneamento (Boxplots)', fontsize=14, fontweight='bold')
    plt.ylabel('Percentual (%)', fontsize=12)
    plt.xlabel('Indicador', fontsize=12)
    plt.grid(True, axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'boxplot_indicators.png', dpi=300, bbox_inches='tight')
    print(f"💾 Salvo: {OUTPUT_DIR / 'boxplot_indicators.png'}")
    plt.close()


def scatter_plots(df):
    """Scatter plots mostrando relações entre indicadores."""
    print_section("6. SCATTER PLOTS - RELAÇÕES ENTRE INDICADORES")

    # Pares de interesse
    pairs = [
        ('ITA', 'ITE', 'Tratamento de Água vs Esgoto'),
        ('ITA', 'IUE', 'Tratamento de Água vs Uso de Esgoto'),
        ('ITE', 'ITR', 'Tratamento de Esgoto vs Reuso'),
    ]

    valid_pairs = [(x, y, title) for x, y, title in pairs if x in df.columns and y in df.columns]

    if not valid_pairs:
        print("⚠️  Dados insuficientes para scatter plots")
        return

    n_pairs = len(valid_pairs)
    fig, axes = plt.subplots(1, n_pairs, figsize=(6 * n_pairs, 5))
    if n_pairs == 1:
        axes = [axes]

    for idx, (x_col, y_col, title) in enumerate(valid_pairs):
        ax = axes[idx]

        # Scatter plot
        scatter = ax.scatter(df[x_col], df[y_col], alpha=0.6, s=100, c=df.get('nota_total', range(len(df))),
                            cmap='viridis', edgecolors='black', linewidth=0.5)

        # Linha de tendência
        z = np.polyfit(df[x_col].dropna(), df[y_col].dropna(), 1)
        p = np.poly1d(z)
        ax.plot(df[x_col].sort_values(), p(df[x_col].sort_values()), "r--", alpha=0.8, linewidth=2, label='Tendência')

        # Correlação
        corr = df[x_col].corr(df[y_col])
        ax.text(0.05, 0.95, f'Correlação: {corr:.3f}', transform=ax.transAxes,
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                verticalalignment='top', fontsize=10)

        ax.set_xlabel(f'{x_col} (%)', fontsize=11)
        ax.set_ylabel(f'{y_col} (%)', fontsize=11)
        ax.set_title(title, fontsize=12, fontweight='bold')
        ax.grid(True, alpha=0.3)
        ax.legend()

        # Colorbar
        if 'nota_total' in df.columns:
            plt.colorbar(scatter, ax=ax, label='Nota Total')

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'scatter_indicators.png', dpi=300, bbox_inches='tight')
    print(f"💾 Salvo: {OUTPUT_DIR / 'scatter_indicators.png'}")
    plt.close()


def ranking_visualization(df):
    """Visualiza ranking das cidades."""
    print_section("7. VISUALIZAÇÃO DO RANKING")

    if 'ranking_geral' not in df.columns or 'municipio' not in df.columns:
        print("⚠️  Dados de ranking não disponíveis")
        return

    # Top 15 e Bottom 10
    df_sorted = df.sort_values('ranking_geral')

    top15 = df_sorted.head(15)
    bottom10 = df_sorted.tail(10)

    # Plot Top 15
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 8))

    # Top 15
    colors_top = plt.cm.Greens(np.linspace(0.4, 0.9, len(top15)))
    ax1.barh(range(len(top15)), top15.get('nota_total', top15.get('ITA', [0]*len(top15))),
             color=colors_top, edgecolor='black', linewidth=0.5)
    ax1.set_yticks(range(len(top15)))
    ax1.set_yticklabels([f"{row['ranking_geral']}. {row['municipio']}" for _, row in top15.iterrows()])
    ax1.set_xlabel('Nota Total', fontsize=12)
    ax1.set_title('🏆 Top 15 Cidades - Ranking de Saneamento', fontsize=14, fontweight='bold')
    ax1.grid(True, axis='x', alpha=0.3)
    ax1.invert_yaxis()

    # Bottom 10
    colors_bottom = plt.cm.Reds(np.linspace(0.4, 0.9, len(bottom10)))
    ax2.barh(range(len(bottom10)), bottom10.get('nota_total', bottom10.get('ITA', [0]*len(bottom10))),
             color=colors_bottom, edgecolor='black', linewidth=0.5)
    ax2.set_yticks(range(len(bottom10)))
    ax2.set_yticklabels([f"{row['ranking_geral']}. {row['municipio']}" for _, row in bottom10.iterrows()])
    ax2.set_xlabel('Nota Total', fontsize=12)
    ax2.set_title('📉 Bottom 10 Cidades - Ranking de Saneamento', fontsize=14, fontweight='bold')
    ax2.grid(True, axis='x', alpha=0.3)
    ax2.invert_yaxis()

    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'ranking_top_bottom.png', dpi=300, bbox_inches='tight')
    print(f"💾 Salvo: {OUTPUT_DIR / 'ranking_top_bottom.png'}")
    plt.close()


def state_comparison(df):
    """Compara indicadores por estado."""
    print_section("8. COMPARAÇÃO POR ESTADO")

    if 'uf' not in df.columns:
        print("⚠️  Coluna 'uf' não encontrada")
        return

    indicators = ['ITA', 'ITE', 'IUE', 'ITR']
    available = [col for col in indicators if col in df.columns]

    if not available:
        print("⚠️  Indicadores não disponíveis")
        return

    # Calcular médias por estado
    state_stats = df.groupby('uf')[available].mean().sort_values(available[0], ascending=False)

    print("📊 Médias dos Indicadores por Estado:")
    print(state_stats.round(2))

    # Plot
    state_stats.plot(kind='bar', figsize=(14, 6), width=0.8, edgecolor='black', linewidth=0.5)
    plt.title('Comparação de Indicadores de Saneamento por Estado', fontsize=14, fontweight='bold')
    plt.xlabel('Estado (UF)', fontsize=12)
    plt.ylabel('Percentual Médio (%)', fontsize=12)
    plt.legend(title='Indicador', fontsize=10)
    plt.xticks(rotation=0)
    plt.grid(True, axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'comparison_by_state.png', dpi=300, bbox_inches='tight')
    print(f"💾 Salvo: {OUTPUT_DIR / 'comparison_by_state.png'}")
    plt.close()


def identify_outliers(df):
    """Identifica outliers nos dados."""
    print_section("9. IDENTIFICAÇÃO DE OUTLIERS")

    indicators = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR']
    available = [col for col in indicators if col in df.columns]

    if not available:
        print("⚠️  Indicadores não disponíveis")
        return

    print("🔍 Outliers Identificados (usando método IQR):\n")

    outliers_summary = []

    for indicator in available:
        Q1 = df[indicator].quantile(0.25)
        Q3 = df[indicator].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR

        outliers = df[(df[indicator] < lower_bound) | (df[indicator] > upper_bound)]

        if len(outliers) > 0:
            print(f"{indicator}:")
            print(f"  Range normal: [{lower_bound:.2f}, {upper_bound:.2f}]")
            print(f"  {len(outliers)} outliers encontrados:")

            for _, row in outliers.iterrows():
                cidade = row.get('municipio', 'N/A')
                uf = row.get('uf', 'N/A')
                valor = row[indicator]
                tipo = "Alto" if valor > upper_bound else "Baixo"
                print(f"    - {cidade} ({uf}): {valor:.2f}% ({tipo})")

            outliers_summary.append({
                'indicator': indicator,
                'n_outliers': len(outliers),
                'lower_bound': lower_bound,
                'upper_bound': upper_bound
            })
        else:
            print(f"{indicator}: Nenhum outlier detectado ✓")

        print()

    # Salvar resumo
    if outliers_summary:
        outliers_df = pd.DataFrame(outliers_summary)
        outliers_df.to_csv(OUTPUT_DIR.parent / 'outliers_summary.csv', index=False)
        print(f"💾 Resumo salvo: {OUTPUT_DIR.parent / 'outliers_summary.csv'}")


def generate_summary_report(df):
    """Gera relatório resumido em markdown."""
    print_section("10. GERANDO RELATÓRIO RESUMIDO")

    report_lines = [
        "# 📊 Relatório de Análise Exploratória - Ranking de Saneamento\n",
        f"**Data:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
        "---\n",
        "## 📋 Resumo dos Dados\n",
        f"- **Total de Cidades:** {len(df)}",
        f"- **Estados Representados:** {df['uf'].nunique() if 'uf' in df.columns else 'N/A'}",
        f"- **Anos:** {sorted(df['ano'].unique()) if 'ano' in df.columns else 'N/A'}\n",
        "## 📈 Estatísticas dos Indicadores\n"
    ]

    # Estatísticas
    indicators = ['ITA', 'IUA', 'ITE', 'IUE', 'ITR']
    available = [col for col in indicators if col in df.columns]

    if available:
        stats = df[available].describe()
        report_lines.append("| Indicador | Média | Mediana | Mín | Máx | Std |")
        report_lines.append("|-----------|-------|---------|-----|-----|-----|")

        for indicator in available:
            mean_val = df[indicator].mean()
            median_val = df[indicator].median()
            min_val = df[indicator].min()
            max_val = df[indicator].max()
            std_val = df[indicator].std()

            report_lines.append(
                f"| {indicator} | {mean_val:.2f}% | {median_val:.2f}% | "
                f"{min_val:.2f}% | {max_val:.2f}% | {std_val:.2f} |"
            )

    # Top 10
    if 'ranking_geral' in df.columns and 'municipio' in df.columns:
        report_lines.append("\n## 🏆 Top 10 Cidades\n")
        report_lines.append("| Ranking | Município | UF | ITA | ITE | Nota |")
        report_lines.append("|---------|-----------|----|----|-----|------|")

        top10 = df.sort_values('ranking_geral').head(10)
        for _, row in top10.iterrows():
            report_lines.append(
                f"| {row.get('ranking_geral', 'N/A')} | {row.get('municipio', 'N/A')} | "
                f"{row.get('uf', 'N/A')} | {row.get('ITA', 0):.2f}% | "
                f"{row.get('ITE', 0):.2f}% | {row.get('nota_total', 0):.2f} |"
            )

    # Insights principais
    report_lines.append("\n## 💡 Principais Insights\n")

    if 'ITA' in df.columns:
        ita_mean = df['ITA'].mean()
        ita_high = len(df[df['ITA'] >= 90])
        ita_low = len(df[df['ITA'] < 50])

        report_lines.append(f"1. **ITA Médio:** {ita_mean:.2f}%")
        report_lines.append(f"   - {ita_high} cidades com ITA ≥ 90% (Excelente)")
        report_lines.append(f"   - {ita_low} cidades com ITA < 50% (Crítico)")

    if 'ITE' in df.columns and 'ITA' in df.columns:
        corr_ita_ite = df['ITA'].corr(df['ITE'])
        report_lines.append(f"\n2. **Correlação ITA × ITE:** {corr_ita_ite:.3f}")
        report_lines.append(f"   - {'Forte' if abs(corr_ita_ite) > 0.7 else 'Moderada' if abs(corr_ita_ite) > 0.4 else 'Fraca'} correlação positiva")

    # Visualizações geradas
    report_lines.append("\n## 📊 Visualizações Geradas\n")
    figures = list(OUTPUT_DIR.glob("*.png"))
    for fig in sorted(figures):
        report_lines.append(f"- ![{fig.stem}]({fig.name})")

    # Salvar relatório
    report_path = OUTPUT_DIR.parent / 'EDA_REPORT.md'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))

    print(f"✅ Relatório salvo: {report_path}")


def main():
    """Função principal."""
    print("="*80)
    print("  ANÁLISE EXPLORATÓRIA DE DADOS (EDA)")
    print("  Ranking de Saneamento Básico no Brasil")
    print("="*80)

    # 1. Carregar dados
    df = load_data()

    # 2. Estatísticas descritivas
    descriptive_statistics(df)

    # 3. Análise de correlação
    df_enhanced = correlation_analysis(df)

    # 4. Distribuições
    distribution_plots(df)

    # 5. Boxplots
    boxplot_comparison(df)

    # 6. Scatter plots
    scatter_plots(df)

    # 7. Ranking
    ranking_visualization(df)

    # 8. Comparação por estado
    state_comparison(df)

    # 9. Outliers
    identify_outliers(df)

    # 10. Relatório
    generate_summary_report(df)

    print_section("✅ ANÁLISE CONCLUÍDA COM SUCESSO!")

    print(f"\n📁 Arquivos gerados:")
    print(f"  - Figuras: {OUTPUT_DIR}/")
    print(f"  - Relatório: reports/EDA_REPORT.md")
    print(f"  - Outliers: reports/outliers_summary.csv")

    print("\n🚀 Próximos passos:")
    print("  1. Revisar visualizações em reports/figures/")
    print("  2. Ler relatório em reports/EDA_REPORT.md")
    print("  3. Prosseguir para Fase 3: Feature Engineering")


if __name__ == "__main__":
    main()
