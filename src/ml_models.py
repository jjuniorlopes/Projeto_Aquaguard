# src/ml_models.py
# encapsula a lógica de treinamento e avaliação dos modelos de regressão e classificação.

import pandas as pd
import numpy as np
import streamlit as st
from sklearn.model_selection import train_test_split, GridSearchCV, KFold
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor, GradientBoostingClassifier
from sklearn.tree import DecisionTreeRegressor, DecisionTreeClassifier
from sklearn.svm import SVR, SVC
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error, accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, classification_report
import matplotlib.pyplot as plt
import seaborn as sns

# Importar funções de pré-processamento do utils
from src.utils import preprocess_data, create_engineering_features

# --- Funções para Regressão ---

def train_and_evaluate_regressor(df, target_column, feature_columns):
    """
    Treina e avalia o melhor modelo de regressão para a coluna alvo.
    Retorna o melhor modelo, as métricas e um DataFrame de previsões.
    """
    st.subheader(f"⚙️ Análise de Regressão para **{target_column}**")

    # 1. Coleta e Preparação de Dados (aqui usamos as funções utilitárias)
    df_processed = preprocess_data(df.copy())
    df_engineered = create_engineering_features(df_processed.copy())

    # Filtrar feature_columns para incluir apenas as que existem em df_engineered
    available_features = [col for col in feature_columns if col in df_engineered.columns]
    missing_features = [col for col in feature_columns if col not in df_engineered.columns]

    if missing_features:
        st.warning(f"Features não encontradas nos dados e serão ignoradas: {missing_features}")

    if not available_features:
        st.error(f"Nenhuma feature válida encontrada para o modelo de regressão '{target_column}'.")
        return None, {}, pd.DataFrame(), None

    X = df_engineered[available_features]
    y = df_engineered[target_column]

    # Remover linhas com NaN na variável alvo após pré-processamento
    initial_rows = X.shape[0]
    combined = pd.concat([X, y], axis=1).dropna()
    if combined.shape[0] < initial_rows:
        st.warning(f"Foram removidas {initial_rows - combined.shape[0]} linhas devido a valores ausentes em features ou no alvo '{target_column}' após o pré-processamento.")
    X = combined[available_features]
    y = combined[target_column]

    if X.empty or y.empty:
        st.error(f"Dados insuficientes para treinar o modelo de regressão para '{target_column}' após o pré-processamento.")
        return None, {}, pd.DataFrame(), None

    # 4. Divisão dos Dados
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    st.write(f"Dados divididos: Treino ({len(X_train)} amostras), Teste ({len(X_test)} amostras).")

    # Normalização/Escalonamento
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    st.write("Dados escalonados usando StandardScaler.")

    models = {
        'Linear Regression': LinearRegression(),
        'Random Forest Regressor': RandomForestRegressor(random_state=42),
        'Gradient Boosting Regressor': GradientBoostingRegressor(random_state=42),
        'SVR': SVR(),
    }

    best_model = None
    best_r2 = -np.inf
    best_model_name = ""
    all_metrics = {}

    for name, model in models.items():
        st.write(f"Treinando e avaliando: {name}...")
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
        
        mse = mean_squared_error(y_test, y_pred)
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(y_test, y_pred)
        r2 = r2_score(y_test, y_pred)

        metrics = {'MSE': mse, 'RMSE': rmse, 'MAE': mae, 'R2': r2}
        all_metrics[name] = metrics

        st.write(f"  {name} - R²: {r2:.4f}, RMSE: {rmse:.4f}")

        if r2 > best_r2:
            best_r2 = r2
            best_model = model
            best_model_name = name

    st.success(f"🏆 Melhor Modelo para {target_column}: **{best_model_name}** com R² de {best_r2:.4f}")
    
    # 7. Otimização de Hiperparâmetros para o melhor modelo (exemplo com Random Forest)
    if best_model_name == 'Random Forest Regressor':
        st.info("Otimizando hiperparâmetros para Random Forest Regressor...")
        param_grid = {
            'n_estimators': [50, 100],
            'max_depth': [5, 10],
            'min_samples_leaf': [1, 2]
        }
        grid_search = GridSearchCV(best_model, param_grid, cv=KFold(n_splits=3, shuffle=True, random_state=42), scoring='r2', n_jobs=-1, verbose=0)
        grid_search.fit(X_train_scaled, y_train)
        best_model = grid_search.best_estimator_
        st.write(f"Melhores hiperparâmetros encontrados: {grid_search.best_params_}")
        
        y_pred_tuned = best_model.predict(X_test_scaled)
        r2_tuned = r2_score(y_test, y_pred_tuned)
        st.success(f"R² do modelo otimizado: {r2_tuned:.4f}")
        y_pred = y_pred_tuned # Usar previsões do modelo otimizado
        all_metrics[best_model_name]['R2_Tuned'] = r2_tuned

    elif best_model_name == 'Gradient Boosting Regressor':
        st.info("Otimizando hiperparâmetros para Gradient Boosting Regressor...")
        param_grid = {
            'n_estimators': [50, 100],
            'learning_rate': [0.05, 0.1],
            'max_depth': [3, 5]
        }
        grid_search = GridSearchCV(best_model, param_grid, cv=KFold(n_splits=3, shuffle=True, random_state=42), scoring='r2', n_jobs=-1, verbose=0)
        grid_search.fit(X_train_scaled, y_train)
        best_model = grid_search.best_estimator_
        st.write(f"Melhores hiperparâmetros encontrados: {grid_search.best_params_}")
        
        y_pred_tuned = best_model.predict(X_test_scaled)
        r2_tuned = r2_score(y_test, y_pred_tuned)
        st.success(f"R² do modelo otimizado: {r2_tuned:.4f}")
        y_pred = y_pred_tuned # Usar previsões do modelo otimizado
        all_metrics[best_model_name]['R2_Tuned'] = r2_tuned

    # Preparar DataFrame de Previsões para visualização
    predictions_df = pd.DataFrame({
        'Real': y_test,
        'Previsto': y_pred
    })
    
    st.write("---")
    st.write(f"**Métricas Detalhadas do Melhor Modelo ({best_model_name}):**")
    st.table(pd.DataFrame([all_metrics[best_model_name]]).T.rename(columns={0: 'Valor'}))

    # Plotar comparação Real vs Previsto
    fig_comp, ax_comp = plt.subplots(figsize=(10, 6))
    sns.scatterplot(x=y_test, y=y_pred, ax=ax_comp, alpha=0.6)
    ax_comp.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
    ax_comp.set_title(f'Real vs. Previsto para {target_column} ({best_model_name})')
    ax_comp.set_xlabel('Valores Reais')
    ax_comp.set_ylabel('Valores Previstos')
    st.pyplot(fig_comp)

    return best_model, all_metrics[best_model_name], predictions_df, scaler # Retorna o scaler para usar em previsões futuras

# --- Funções para Classificação ---

def train_and_evaluate_classifier(df, target_column, feature_columns, categories):
    """
    Treina e avalia o melhor modelo de classificação para a coluna alvo.
    Retorna o melhor modelo, as métricas e um DataFrame de previsões.
    """
    st.subheader(f"⚙️ Análise de Classificação para **{target_column}**")

    # 1. Coleta e Preparação de Dados (aqui usamos as funções utilitárias)
    df_processed = preprocess_data(df.copy())
    df_engineered = create_engineering_features(df_processed.copy())

    # Criar a coluna alvo categórica (se ainda não existir, ou recriar para garantir)
    if target_column == 'H2S_RISK':
        df_engineered[target_column] = pd.cut(df_engineered['H2S'], 
                                              bins=[0, 5, 15, np.inf], 
                                              labels=['Baixo', 'Moderado', 'Alto'], 
                                              right=False)
        st.info("Criada categoria de risco H2S: Baixo (<5), Moderado (5-15), Alto (>=15).")
    elif target_column == 'OD_RISK':
        df_engineered[target_column] = pd.cut(df_engineered['OD_MGL'], 
                                              bins=[0, 2, 5, np.inf], 
                                              labels=['Inóspito', 'Estresse', 'Saudável'], 
                                              right=False)
        st.info("Criada categoria de risco OD: Inóspito (<2), Estresse (2-5), Saudável (>=5).")
    elif target_column == 'PAS_PAD_RISK': # Exemplo de risco de saúde combinando PAS e PAD
        # Simplificação: Alto risco se PAS > 140 ou PAD > 90
        df_engineered[target_column] = np.where((df_engineered['PAS'] > 140) | (df_engineered['PAD'] > 90), 'Alto Risco', 'Baixo Risco')
        st.info("Criada categoria de risco PAS/PAD: Alto Risco (PAS > 140 ou PAD > 90), Baixo Risco (Caso contrário).")


    # Filtrar feature_columns para incluir apenas as que existem em df_engineered
    available_features = [col for col in feature_columns if col in df_engineered.columns]
    missing_features = [col for col in feature_columns if col not in df_engineered.columns]

    if missing_features:
        st.warning(f"Features não encontradas nos dados e serão ignoradas: {missing_features}")

    if not available_features:
        st.error(f"Nenhuma feature válida encontrada para o modelo de classificação '{target_column}'.")
        return None, {}, pd.DataFrame(), None

    X = df_engineered[available_features]
    y = df_engineered[target_column]

    # Remover linhas com NaN na variável alvo após pré-processamento
    initial_rows = X.shape[0]
    combined = pd.concat([X, y], axis=1).dropna()
    if combined.shape[0] < initial_rows:
        st.warning(f"Foram removidas {initial_rows - combined.shape[0]} linhas devido a valores ausentes em features ou no alvo '{target_column}' após o pré-processamento.")
    X = combined[available_features]
    y = combined[target_column]

    if X.empty or y.empty:
        st.error(f"Dados insuficientes para treinar o modelo de classificação para '{target_column}' após o pré-processamento.")
        return None, {}, pd.DataFrame(), None

    # Codificar variáveis categóricas se houver no X (ex: PH_Category)
    if 'PH_Category' in X.columns:
        X = pd.get_dummies(X, columns=['PH_Category'], drop_first=True, dummy_na=False)

    # 4. Divisão dos Dados
    # Usar stratify para manter a proporção das classes
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    st.write(f"Dados divididos: Treino ({len(X_train)} amostras), Teste ({len(X_test)} amostras).")

    # Normalização/Escalonamento
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    st.write("Dados escalonados usando StandardScaler.")

    models = {
        'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
        'Random Forest Classifier': RandomForestClassifier(random_state=42),
        'Gradient Boosting Classifier': GradientBoostingClassifier(random_state=42),
        'SVC': SVC(random_state=42, probability=True), # probability=True para ROC AUC
    }

    best_model = None
    best_f1 = -np.inf # Usar F1-score para multi-classe ou AUC para binário
    best_model_name = ""
    all_metrics = {}

    for name, model in models.items():
        st.write(f"Treinando e avaliando: {name}...")
        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)
        
        accuracy = accuracy_score(y_test, y_pred)
        report = classification_report(y_test, y_pred, output_dict=True)
        f1 = report['weighted avg']['f1-score'] # F1-score ponderado para multi-classe

        metrics = {'Accuracy': accuracy, 'F1-Score (weighted)': f1, 'Report': report}
        all_metrics[name] = metrics

        st.write(f"  {name} - Acurácia: {accuracy:.4f}, F1-Score: {f1:.4f}")

        if f1 > best_f1:
            best_f1 = f1
            best_model = model
            best_model_name = name

    st.success(f"🏆 Melhor Modelo para {target_column}: **{best_model_name}** com F1-Score (weighted) de {best_f1:.4f}")

    # 7. Otimização de Hiperparâmetros para o melhor modelo (exemplo com Random Forest)
    if best_model_name == 'Random Forest Classifier':
        st.info("Otimizando hiperparâmetros para Random Forest Classifier...")
        param_grid = {
            'n_estimators': [50, 100],
            'max_depth': [5, 10],
            'min_samples_leaf': [1, 2]
        }
        grid_search = GridSearchCV(best_model, param_grid, cv=KFold(n_splits=3, shuffle=True, random_state=42), scoring='f1_weighted', n_jobs=-1, verbose=0)
        grid_search.fit(X_train_scaled, y_train)
        best_model = grid_search.best_estimator_
        st.write(f"Melhores hiperparâmetros encontrados: {grid_search.best_params_}")
        
        y_pred_tuned = best_model.predict(X_test_scaled)
        f1_tuned = accuracy_score(y_test, y_pred_tuned)
        st.success(f"F1-Score do modelo otimizado: {f1_tuned:.4f}")
        y_pred = y_pred_tuned # Usar previsões do modelo otimizado
        all_metrics[best_model_name]['F1_Tuned'] = f1_tuned

    elif best_model_name == 'Gradient Boosting Classifier':
        st.info("Otimizando hiperparâmetros para Gradient Boosting Classifier...")
        param_grid = {
            'n_estimators': [50, 100],
            'learning_rate': [0.05, 0.1],
            'max_depth': [3, 5]
        }
        grid_search = GridSearchCV(best_model, param_grid, cv=KFold(n_splits=3, shuffle=True, random_state=42), scoring='f1_weighted', n_jobs=-1, verbose=0)
        grid_search.fit(X_train_scaled, y_train)
        best_model = grid_search.best_estimator_
        st.write(f"Melhores hiperparâmetros encontrados: {grid_search.best_params_}")
        
        y_pred_tuned = best_model.predict(X_test_scaled)
        f1_tuned = accuracy_score(y_test, y_pred_tuned)
        st.success(f"F1-Score do modelo otimizado: {f1_tuned:.4f}")
        y_pred = y_pred_tuned # Usar previsões do modelo otimizado
        all_metrics[best_model_name]['F1_Tuned'] = f1_tuned

    st.write("---")
    st.write(f"**Matriz de Confusão do Melhor Modelo ({best_model_name}):**")
    fig_cm, ax_cm = plt.subplots(figsize=(8, 6))
    sns.heatmap(confusion_matrix(y_test, y_pred), annot=True, fmt='d', cmap='Blues', ax=ax_cm, 
                xticklabels=best_model.classes_, yticklabels=best_model.classes_)
    ax_cm.set_xlabel('Previsto')
    ax_cm.set_ylabel('Real')
    ax_cm.set_title(f'Matriz de Confusão para {target_column}')
    st.pyplot(fig_cm)

    st.write(f"**Relatório de Classificação Detalhado do Melhor Modelo ({best_model_name}):**")
    st.text(classification_report(y_test, y_pred))

    predictions_df = pd.DataFrame({
        'Real': y_test,
        'Previsto': y_pred
    })

    return best_model, all_metrics[best_model_name], predictions_df, scaler # Retorna o scaler para usar em previsões futuras


# --- Funções de Previsão ---
def make_regression_prediction(model, scaler, new_data_dict, feature_columns):
    """
    Faz uma previsão de regressão com um modelo treinado.
    new_data_dict: dicionário com novas features para prever.
    """
    new_data_df = pd.DataFrame([new_data_dict])
    # Garantir que as colunas estão na mesma ordem do treinamento
    new_data_df = new_data_df[feature_columns] 
    new_data_scaled = scaler.transform(new_data_df)
    prediction = model.predict(new_data_scaled)[0]
    return prediction

def make_classification_prediction(model, scaler, new_data_dict, feature_columns):
    """
    Faz uma previsão de classificação com um modelo treinado.
    new_data_dict: dicionário com novas features para prever.
    """
    new_data_df = pd.DataFrame([new_data_dict])
    # Adicionar colunas dummy para PH_Category se existirem no treinamento
    # Assumimos que 'PH_Category' é uma feature que precisa de one-hot encoding
    # Precisamos garantir que as colunas dummy estejam presentes e em ordem.
    # Exemplo: Se 'PH_Category' foi transformada em 'PH_Category_Neutro', 'PH_Category_Basico'
    if 'PH_Category' in new_data_df.columns:
        new_data_df = pd.get_dummies(new_data_df, columns=['PH_Category'], drop_first=True, dummy_na=False)
        # Garantir que todas as colunas dummy presentes no treinamento estejam aqui, preenchendo com 0 se ausentes
        training_cols_minus_category = [col for col in feature_columns if not col.startswith('PH_Category_')]
        dummy_cols_trained = [col for col in feature_columns if col.startswith('PH_Category_')]
        for d_col in dummy_cols_trained:
            if d_col not in new_data_df.columns:
                new_data_df[d_col] = 0
        new_data_df = new_data_df[feature_columns] # Reordenar e incluir todas as colunas dummy
    else:
        new_data_df = new_data_df[feature_columns]

    new_data_scaled = scaler.transform(new_data_df)
    prediction = model.predict(new_data_scaled)[0]
    # Se o modelo for SVC com probability=True, podemos obter as probabilidades
    probabilities = model.predict_proba(new_data_scaled)[0]
    class_labels = model.classes_
    prob_dict = dict(zip(class_labels, probabilities))
    return prediction, prob_dict