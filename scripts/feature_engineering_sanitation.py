"""
Feature Engineering - Dados de Saneamento.

Este script implementa feature engineering completo para melhorar
modelos de Machine Learning:

1. Criação de features derivadas (20+ features)
2. Feature selection (RFE, importância)
3. Normalização e scaling
4. Encoding de variáveis categóricas
5. Train/test split estratificado
6. Validação e exportação
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys
import joblib

from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder
from sklearn.feature_selection import RFE, SelectKBest, f_regression, mutual_info_regression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src import create_sanitation_features

# Configurações
OUTPUT_DIR = Path("reports/feature_engineering")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

MODELS_DIR = Path("models")
MODELS_DIR.mkdir(parents=True, exist_ok=True)


def print_section(title):
    """Imprime seção formatada."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def load_data():
    """Carrega dados para feature engineering."""
    print_section("1. CARREGANDO DADOS")

    csv_path = Path("data/ranking_saneamento/processed/ranking_2025_sample.csv")

    if not csv_path.exists():
        print(f"❌ Arquivo não encontrado: {csv_path}")
        print("\n💡 Execute primeiro:")
        print("   poetry run python scripts/extract_sanitation_manual.py")
        sys.exit(1)

    df = pd.read_csv(csv_path)
    print(f"✅ {len(df)} registros carregados")
    print(f"📊 {len(df.columns)} colunas originais")

    return df


def create_advanced_features(df):
    """
    Cria features avançadas além das básicas.

    Adiciona:
    - Agregações estatísticas
    - Features de domínio (saneamento)
    - Interações complexas
    """
    print_section("2. CRIANDO FEATURES AVANÇADAS")

    df_enhanced = df.copy()

    # Usar função já implementada em utils.py
    from src import create_sanitation_features
    df_enhanced = create_sanitation_features(df_enhanced)

    n_new_basic = len(df_enhanced.columns) - len(df.columns)
    print(f"✅ {n_new_basic} features básicas criadas (via create_sanitation_features)")

    # Features adicionais específicas para ML
    print("\nCriando features adicionais...")

    # 1. Percentis e rankings
    if 'ranking_geral' in df.columns:
        total_cities = df['ranking_geral'].max()
        df_enhanced['ranking_percentile'] = (1 - df['ranking_geral'] / total_cities) * 100
        df_enhanced['is_top10'] = (df['ranking_geral'] <= 10).astype(int)
        df_enhanced['is_top25'] = (df['ranking_geral'] <= 25).astype(int)
        print("  ✓ Features de ranking (percentile, top10, top25)")

    # 2. Variações absolutas
    if 'ITA' in df.columns and 'ITE' in df.columns:
        df_enhanced['variacao_agua_esgoto'] = abs(df['ITA'] - df['ITE'])
        print("  ✓ Variação absoluta água-esgoto")

    # 3. Combinações lineares ponderadas
    if all(col in df.columns for col in ['ITA', 'IUA']):
        df_enhanced['eficiencia_agua'] = 0.7 * df['ITA'] + 0.3 * df['IUA']
        print("  ✓ Eficiência de água (ponderada)")

    if all(col in df.columns for col in ['ITE', 'IUE']):
        df_enhanced['eficiencia_esgoto'] = 0.7 * df['ITE'] + 0.3 * df['IUE']
        print("  ✓ Eficiência de esgoto (ponderada)")

    # 4. Flags binários adicionais
    if 'ITA' in df.columns:
        df_enhanced['ita_excelente'] = (df['ITA'] >= 95).astype(int)
        df_enhanced['ita_critico'] = (df['ITA'] < 70).astype(int)
        print("  ✓ Flags de qualidade do ITA")

    if 'ITE' in df.columns:
        df_enhanced['ite_excelente'] = (df['ITE'] >= 95).astype(int)
        df_enhanced['ite_critico'] = (df['ITE'] < 70).astype(int)
        print("  ✓ Flags de qualidade do ITE")

    # 5. Médias harmônicas e geométricas
    if 'ITA' in df.columns and 'ITE' in df.columns:
        # Média harmônica (penaliza valores baixos)
        df_enhanced['media_harmonica_agua_esgoto'] = 2 / (1/(df['ITA']+1) + 1/(df['ITE']+1))

        # Média geométrica
        df_enhanced['media_geometrica_agua_esgoto'] = np.sqrt(df['ITA'] * df['ITE'])
        print("  ✓ Médias harmônica e geométrica")

    # 6. Desvios da mediana
    for col in ['ITA', 'ITE', 'IUE', 'ITR']:
        if col in df.columns:
            median_val = df[col].median()
            df_enhanced[f'{col}_desvio_mediana'] = df[col] - median_val
            print(f"  ✓ Desvio da mediana para {col}")

    # 7. Z-scores (padronização manual para análise)
    for col in ['ITA', 'ITE']:
        if col in df.columns:
            mean_val = df[col].mean()
            std_val = df[col].std()
            if std_val > 0:
                df_enhanced[f'{col}_zscore'] = (df[col] - mean_val) / std_val
                print(f"  ✓ Z-score para {col}")

    # 8. Bins/quartis
    if 'ITA' in df.columns:
        df_enhanced['ITA_quartil'] = pd.qcut(df['ITA'], q=4, labels=[1, 2, 3, 4], duplicates='drop').astype(float)
        print("  ✓ Quartis do ITA")

    n_new_advanced = len(df_enhanced.columns) - len(df.columns)
    print(f"\n✅ Total: {n_new_advanced} novas features criadas")

    return df_enhanced


def encode_categorical_features(df):
    """Codifica variáveis categóricas."""
    print_section("3. CODIFICANDO VARIÁVEIS CATEGÓRICAS")

    df_encoded = df.copy()
    encoders = {}

    # 1. Label Encoding para UF
    if 'uf' in df.columns:
        le_uf = LabelEncoder()
        df_encoded['uf_encoded'] = le_uf.fit_transform(df['uf'])
        encoders['uf'] = le_uf
        print(f"✅ UF codificado: {len(le_uf.classes_)} estados")
        print(f"   Mapeamento: {dict(zip(le_uf.classes_, le_uf.transform(le_uf.classes_)))}")

    # 2. One-Hot Encoding para UF (alternativa)
    if 'uf' in df.columns:
        uf_dummies = pd.get_dummies(df['uf'], prefix='uf', drop_first=True)
        df_encoded = pd.concat([df_encoded, uf_dummies], axis=1)
        print(f"✅ UF one-hot: {len(uf_dummies.columns)} colunas criadas")

    # 3. Binning de ITA_nivel (se já não existir como numérico)
    if 'ITA_nivel' in df.columns and df['ITA_nivel'].dtype == 'object':
        nivel_map = {'Crítico': 0, 'Regular': 1, 'Bom': 2}
        df_encoded['ITA_nivel_encoded'] = df['ITA_nivel'].map(nivel_map)
        print("✅ ITA_nivel codificado")

    # Salvar encoders
    joblib.dump(encoders, MODELS_DIR / 'categorical_encoders.pkl')
    print(f"\n💾 Encoders salvos: {MODELS_DIR / 'categorical_encoders.pkl'}")

    return df_encoded, encoders


def select_features_rfe(X, y, n_features=15):
    """
    Seleciona features usando Recursive Feature Elimination.

    Args:
        X: Features
        y: Target
        n_features: Número de features a selecionar

    Returns:
        Tupla (selected_features, rfe_object, rankings)
    """
    print_section("4. FEATURE SELECTION - RFE (Recursive Feature Elimination)")

    # Garantir que não há NaNs
    mask = ~(X.isnull().any(axis=1) | y.isnull())
    X_clean = X[mask]
    y_clean = y[mask]

    print(f"Dados limpos: {len(X_clean)} amostras, {len(X.columns)} features")

    # Usar Random Forest como estimador
    rf = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)

    # RFE
    print(f"\nExecutando RFE para selecionar {n_features} features...")
    rfe = RFE(estimator=rf, n_features_to_select=n_features, step=1)
    rfe.fit(X_clean, y_clean)

    # Features selecionadas
    selected_features = X.columns[rfe.support_].tolist()
    rankings = pd.DataFrame({
        'feature': X.columns,
        'ranking': rfe.ranking_,
        'selected': rfe.support_
    }).sort_values('ranking')

    print("\n🏆 Top Features Selecionadas pelo RFE:")
    print(rankings.head(n_features).to_string(index=False))

    # Salvar
    rankings.to_csv(OUTPUT_DIR / 'rfe_feature_rankings.csv', index=False)
    print(f"\n💾 Rankings salvos: {OUTPUT_DIR / 'rfe_feature_rankings.csv'}")

    return selected_features, rfe, rankings


def select_features_importance(X, y, n_features=15):
    """
    Seleciona features usando Random Forest Feature Importance.

    Args:
        X: Features
        y: Target
        n_features: Número de features a selecionar

    Returns:
        Tupla (selected_features, importances_df)
    """
    print_section("5. FEATURE SELECTION - Random Forest Importance")

    # Limpar dados
    mask = ~(X.isnull().any(axis=1) | y.isnull())
    X_clean = X[mask]
    y_clean = y[mask]

    print(f"Dados limpos: {len(X_clean)} amostras, {len(X.columns)} features")

    # Treinar Random Forest
    print("\nTreinando Random Forest...")
    rf = RandomForestRegressor(n_estimators=200, max_depth=15, random_state=42, n_jobs=-1)
    rf.fit(X_clean, y_clean)

    # Importâncias
    importances = pd.DataFrame({
        'feature': X.columns,
        'importance': rf.feature_importances_
    }).sort_values('importance', ascending=False)

    # Top N
    selected_features = importances.head(n_features)['feature'].tolist()

    print("\n🏆 Top Features por Importância:")
    print(importances.head(n_features).to_string(index=False))

    # Visualizar
    plt.figure(figsize=(12, 8))
    top_20 = importances.head(20)
    plt.barh(range(len(top_20)), top_20['importance'], color='steelblue', edgecolor='black')
    plt.yticks(range(len(top_20)), top_20['feature'])
    plt.xlabel('Importância', fontsize=12)
    plt.ylabel('Feature', fontsize=12)
    plt.title('Top 20 Features por Importância (Random Forest)', fontsize=14, fontweight='bold')
    plt.gca().invert_yaxis()
    plt.grid(True, axis='x', alpha=0.3)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / 'feature_importance_rf.png', dpi=300, bbox_inches='tight')
    print(f"\n💾 Gráfico salvo: {OUTPUT_DIR / 'feature_importance_rf.png'}")
    plt.close()

    # Salvar
    importances.to_csv(OUTPUT_DIR / 'rf_feature_importances.csv', index=False)
    print(f"💾 Importâncias salvas: {OUTPUT_DIR / 'rf_feature_importances.csv'}")

    return selected_features, importances


def select_features_statistical(X, y, n_features=15):
    """
    Seleciona features usando métodos estatísticos.

    Args:
        X: Features
        y: Target
        n_features: Número de features a selecionar

    Returns:
        Tupla (selected_features, scores_df)
    """
    print_section("6. FEATURE SELECTION - Métodos Estatísticos")

    # Limpar dados
    mask = ~(X.isnull().any(axis=1) | y.isnull())
    X_clean = X[mask]
    y_clean = y[mask]

    # F-statistic (correlação linear)
    print("Calculando F-statistic (ANOVA)...")
    selector_f = SelectKBest(score_func=f_regression, k=n_features)
    selector_f.fit(X_clean, y_clean)

    f_scores = pd.DataFrame({
        'feature': X.columns,
        'f_score': selector_f.scores_,
        'selected_f': selector_f.get_support()
    }).sort_values('f_score', ascending=False)

    # Mutual Information (captura relações não lineares)
    print("Calculando Mutual Information...")
    selector_mi = SelectKBest(score_func=mutual_info_regression, k=n_features)
    selector_mi.fit(X_clean, y_clean)

    mi_scores = pd.DataFrame({
        'feature': X.columns,
        'mi_score': selector_mi.scores_,
        'selected_mi': selector_mi.get_support()
    }).sort_values('mi_score', ascending=False)

    # Combinar
    combined = f_scores.merge(mi_scores, on='feature')
    combined['combined_score'] = (
        combined['f_score'] / combined['f_score'].max() +
        combined['mi_score'] / combined['mi_score'].max()
    )
    combined = combined.sort_values('combined_score', ascending=False)

    selected_features = combined.head(n_features)['feature'].tolist()

    print("\n🏆 Top Features (Score Combinado F-stat + MI):")
    print(combined[['feature', 'f_score', 'mi_score', 'combined_score']].head(n_features).to_string(index=False))

    # Salvar
    combined.to_csv(OUTPUT_DIR / 'statistical_feature_scores.csv', index=False)
    print(f"\n💾 Scores salvos: {OUTPUT_DIR / 'statistical_feature_scores.csv'}")

    return selected_features, combined


def normalize_features(X, method='standard'):
    """
    Normaliza/padroniza features.

    Args:
        X: Features DataFrame
        method: 'standard' (z-score) ou 'minmax' (0-1)

    Returns:
        Tupla (X_scaled, scaler)
    """
    print_section(f"7. NORMALIZAÇÃO DE FEATURES - {method.upper()}")

    if method == 'standard':
        scaler = StandardScaler()
        print("Usando StandardScaler (z-score):")
        print("  - Média = 0")
        print("  - Desvio padrão = 1")
    elif method == 'minmax':
        scaler = MinMaxScaler()
        print("Usando MinMaxScaler:")
        print("  - Min = 0")
        print("  - Max = 1")
    else:
        raise ValueError(f"Método inválido: {method}")

    # Fit e transform
    X_scaled = pd.DataFrame(
        scaler.fit_transform(X),
        columns=X.columns,
        index=X.index
    )

    print(f"\n✅ {len(X.columns)} features normalizadas")

    # Estatísticas antes/depois
    print("\n📊 Estatísticas Antes da Normalização:")
    print(X.describe().loc[['mean', 'std', 'min', 'max']].round(2))

    print("\n📊 Estatísticas Depois da Normalização:")
    print(X_scaled.describe().loc[['mean', 'std', 'min', 'max']].round(2))

    # Salvar scaler
    scaler_path = MODELS_DIR / f'scaler_{method}.pkl'
    joblib.dump(scaler, scaler_path)
    print(f"\n💾 Scaler salvo: {scaler_path}")

    return X_scaled, scaler


def create_train_test_split(X, y, test_size=0.2, stratify_col=None):
    """
    Cria split train/test.

    Args:
        X: Features
        y: Target
        test_size: Proporção do test set
        stratify_col: Coluna para estratificação (opcional)

    Returns:
        Tupla (X_train, X_test, y_train, y_test)
    """
    print_section("8. TRAIN/TEST SPLIT")

    # Remover NaNs
    mask = ~(X.isnull().any(axis=1) | y.isnull())
    X_clean = X[mask]
    y_clean = y[mask]

    print(f"Dados limpos: {len(X_clean)} amostras")

    # Estratificação opcional
    stratify = None
    if stratify_col is not None and stratify_col in X_clean.columns:
        stratify = X_clean[stratify_col]
        print(f"Estratificando por: {stratify_col}")

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X_clean, y_clean,
        test_size=test_size,
        random_state=42,
        stratify=stratify
    )

    print(f"\n✅ Split criado:")
    print(f"   Train: {len(X_train)} amostras ({len(X_train)/len(X_clean)*100:.1f}%)")
    print(f"   Test:  {len(X_test)} amostras ({len(X_test)/len(X_clean)*100:.1f}%)")

    # Estatísticas do target
    print(f"\n📊 Estatísticas do Target (y):")
    print(f"   Train - Média: {y_train.mean():.3f}, Std: {y_train.std():.3f}")
    print(f"   Test  - Média: {y_test.mean():.3f}, Std: {y_test.std():.3f}")

    return X_train, X_test, y_train, y_test


def save_processed_data(df, X_train, X_test, y_train, y_test, selected_features):
    """Salva dados processados."""
    print_section("9. SALVANDO DADOS PROCESSADOS")

    # 1. Dataset completo com features
    output_path = Path("data/ranking_saneamento/processed/ranking_2025_features.csv")
    df.to_csv(output_path, index=False)
    print(f"✅ Dataset completo: {output_path}")

    # 2. Train/test sets
    train_path = Path("data/ranking_saneamento/processed/train_set.csv")
    test_path = Path("data/ranking_saneamento/processed/test_set.csv")

    # Combinar X e y
    train_df = X_train.copy()
    train_df['target'] = y_train

    test_df = X_test.copy()
    test_df['target'] = y_test

    train_df.to_csv(train_path, index=False)
    test_df.to_csv(test_path, index=False)

    print(f"✅ Train set: {train_path}")
    print(f"✅ Test set: {test_path}")

    # 3. Lista de features selecionadas
    features_path = OUTPUT_DIR / 'selected_features.txt'
    with open(features_path, 'w') as f:
        f.write('\n'.join(selected_features))
    print(f"✅ Features selecionadas: {features_path}")


def generate_feature_report(df_original, df_enhanced, importances_df):
    """Gera relatório de feature engineering."""
    print_section("10. GERANDO RELATÓRIO")

    report_lines = [
        "# 📊 Relatório de Feature Engineering - Ranking de Saneamento\n",
        f"**Data:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n",
        "---\n",
        "## 📋 Resumo\n",
        f"- **Features Originais:** {len(df_original.columns)}",
        f"- **Features Criadas:** {len(df_enhanced.columns) - len(df_original.columns)}",
        f"- **Features Totais:** {len(df_enhanced.columns)}\n",
        "## 🏆 Top 20 Features por Importância\n",
        "| # | Feature | Importância |",
        "|---|---------|-------------|"
    ]

    # Top 20 features
    for idx, row in importances_df.head(20).iterrows():
        report_lines.append(f"| {idx+1} | {row['feature']} | {row['importance']:.4f} |")

    # Features criadas
    report_lines.append("\n## ✨ Categorias de Features Criadas\n")
    report_lines.append("### 1. Scores Agregados")
    report_lines.append("- `score_saneamento` - Média ponderada (ITA 30% + ITE 30% + IUE 20% + ITR 20%)")
    report_lines.append("- `eficiencia_agua` - Eficiência de água (ITA 70% + IUA 30%)")
    report_lines.append("- `eficiencia_esgoto` - Eficiência de esgoto (ITE 70% + IUE 30%)")

    report_lines.append("\n### 2. Interações")
    report_lines.append("- `ITA_x_ITE` - Produto água × esgoto")
    report_lines.append("- `media_harmonica_agua_esgoto` - Média harmônica")
    report_lines.append("- `media_geometrica_agua_esgoto` - Média geométrica")

    report_lines.append("\n### 3. Gaps e Razões")
    report_lines.append("- `gap_agua_esgoto` - ITA - ITE")
    report_lines.append("- `ratio_agua_esgoto` - ITA / (ITE + 1)")
    report_lines.append("- `variacao_agua_esgoto` - |ITA - ITE|")

    report_lines.append("\n### 4. Flags Binários")
    report_lines.append("- `bom_saneamento` - ITA >= 80 AND ITE >= 80")
    report_lines.append("- `ita_excelente` - ITA >= 95")
    report_lines.append("- `ita_critico` - ITA < 70")
    report_lines.append("- `is_top10` - Ranking <= 10")

    report_lines.append("\n### 5. Estatísticas")
    report_lines.append("- `*_desvio_mediana` - Desvio da mediana")
    report_lines.append("- `*_zscore` - Z-score (padronizado)")
    report_lines.append("- `ITA_quartil` - Quartil (1-4)")

    # Arquivos gerados
    report_lines.append("\n## 📁 Arquivos Gerados\n")
    files = list(OUTPUT_DIR.glob("*"))
    for f in sorted(files):
        report_lines.append(f"- `{f.name}`")

    # Salvar
    report_path = OUTPUT_DIR / 'FEATURE_ENGINEERING_REPORT.md'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(report_lines))

    print(f"✅ Relatório salvo: {report_path}")


def main():
    """Função principal."""
    print("=" * 80)
    print("  FEATURE ENGINEERING - DADOS DE SANEAMENTO")
    print("=" * 80)

    # 1. Carregar dados
    df = load_data()

    # 2. Criar features avançadas
    df_enhanced = create_advanced_features(df)

    # 3. Codificar categóricas
    df_encoded, encoders = encode_categorical_features(df_enhanced)

    # 4. Preparar X e y
    # Assumir que vamos prever nota_total (ou outro target)
    # Se não existir, usar ITA como proxy
    if 'nota_total' in df_encoded.columns:
        target_col = 'nota_total'
    elif 'ITA' in df_encoded.columns:
        target_col = 'ITA'
    else:
        print("❌ Nenhum target válido encontrado")
        sys.exit(1)

    y = df_encoded[target_col]

    # Features: tudo exceto target, municipio, uf (não codificado), ano
    exclude_cols = [target_col, 'municipio', 'uf', 'ano', 'ranking_anterior', 'variacao_ranking', 'populacao_total']
    feature_cols = [col for col in df_encoded.columns if col not in exclude_cols]

    # Apenas numéricas
    X = df_encoded[feature_cols].select_dtypes(include=[np.number])

    print(f"\n📊 Preparação Final:")
    print(f"   Target: {target_col}")
    print(f"   Features: {len(X.columns)}")
    print(f"   Amostras: {len(X)}")

    # 5. Feature Selection - RFE
    selected_rfe, rfe_obj, rfe_rankings = select_features_rfe(X, y, n_features=15)

    # 6. Feature Selection - Importance
    selected_importance, importances = select_features_importance(X, y, n_features=15)

    # 7. Feature Selection - Statistical
    selected_statistical, stat_scores = select_features_statistical(X, y, n_features=15)

    # 8. Combinar seleções (união das top features)
    all_selected = list(set(selected_rfe + selected_importance + selected_statistical))
    print(f"\n🎯 Features selecionadas (união de métodos): {len(all_selected)}")

    # 9. Normalizar features selecionadas
    X_selected = X[all_selected]
    X_normalized, scaler = normalize_features(X_selected, method='standard')

    # 10. Train/test split
    X_train, X_test, y_train, y_test = create_train_test_split(
        X_normalized, y, test_size=0.2
    )

    # 11. Salvar dados processados
    save_processed_data(df_encoded, X_train, X_test, y_train, y_test, all_selected)

    # 12. Gerar relatório
    generate_feature_report(df, df_enhanced, importances)

    print_section("✅ FEATURE ENGINEERING CONCLUÍDO COM SUCESSO!")

    print(f"\n📁 Arquivos gerados:")
    print(f"   - Dados: data/ranking_saneamento/processed/")
    print(f"   - Relatórios: {OUTPUT_DIR}/")
    print(f"   - Modelos: {MODELS_DIR}/")

    print("\n🚀 Próximos passos:")
    print("  1. Revisar features selecionadas")
    print("  2. Treinar modelos de ML (Fase 4)")
    print("  3. Comparar baseline vs enhanced")


if __name__ == "__main__":
    main()
