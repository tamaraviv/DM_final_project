"""
war_economic_impact_regression.py

A modular Machine Learning pipeline to predict the macroeconomic impact of warfare.
This script trains a RandomForestRegressor to forecast Post-War GDP Impact (%) based on
historical macroeconomic momentum, combat casualties, and geographic/taxonomic conflict factors.

Ready for GitHub Repository Deployment.
"""

import os
import pandas as pd
import numpy as np
from typing import Tuple, List, Dict

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.dummy import DummyRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error


def load_and_preprocess_data(file_path: str) -> Tuple[pd.DataFrame, pd.Series, List[str]]:
    """
    Loads raw conflict dataset, drops nulls, and applies categorical encoding.
    
    Args:
        file_path (str): The path to the CSV dataset.
        
    Returns:
        Tuple[pd.DataFrame, pd.Series, List[str]]: Processed feature matrix X, target vector y, and feature names.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Dataset not found at {file_path}. Please check the path.")
        
    df = pd.read_csv(file_path)
    
    # Strictly handle any residual missing values to ensure model integrity
    df = df.dropna(subset=['Post_War_Impact', 'Pre_War_GDP_Trend', 'Casualties', 'War_on_Own_Soil', 'War_Type'])
    
    # 1. Binary Mapping: Convert Boolean/String to 1/0 integers
    df['War_on_Own_Soil_Binary'] = df['War_on_Own_Soil'].astype(int)
    
    # 2. One-Hot Encoding: Conflict Taxonomy (Civil vs Interstate)
    war_type_dummies = pd.get_dummies(df['War_Type'], prefix='War_Type', dtype=int)
    df_encoded = pd.concat([df, war_type_dummies], axis=1)
    
    # Define Target and Features
    feature_cols = ['Pre_War_GDP_Trend', 'Casualties', 'War_on_Own_Soil_Binary'] + list(war_type_dummies.columns)
    X = df_encoded[feature_cols]
    y = df_encoded['Post_War_Impact']
    
    return X, y, feature_cols


def train_and_evaluate_model(X: pd.DataFrame, y: pd.Series) -> Tuple[RandomForestRegressor, Dict[str, float]]:
    """
    Splits data, trains the Random Forest regression model, and evaluates it against a baseline predictor.
    
    Args:
        X (pd.DataFrame): Feature matrix.
        y (pd.Series): Target variable (Continuous GDP Growth Impact %).
        
    Returns:
        Tuple[RandomForestRegressor, Dict[str, float]]: The trained model and a dictionary of evaluation metrics.
    """
    # Train/Test Split (80/20) with deterministic seed for reproducibility
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42)
    
    print(f"Model Training initiated on {len(X_train)} samples...")
    # Initialize and fit RandomForestRegressor
    model = RandomForestRegressor(
        n_estimators=150, 
        max_depth=6, 
        min_samples_leaf=1, 
        random_state=42
    )
    model.fit(X_train, y_train)
    
    # Predict and evaluate primary model
    y_pred = model.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    mae = mean_absolute_error(y_test, y_pred)
    
    # Predict and evaluate Baseline (Naive Mean Guessing)
    dummy = DummyRegressor(strategy="mean")
    dummy.fit(X_train, y_train)
    y_pred_dummy = dummy.predict(X_test)
    rmse_dummy = np.sqrt(mean_squared_error(y_test, y_pred_dummy))
    
    # Calculate Error Reduction Percentage vs. Baseline
    rmse_reduction = ((rmse_dummy - rmse) / rmse_dummy) * 100
    
    metrics = {
        'mse': mse,
        'rmse': rmse,
        'mae': mae,
        'rmse_baseline': rmse_dummy,
        'rmse_improvement_pct': rmse_reduction
    }
    
    return model, metrics


def analyze_feature_importance(model: RandomForestRegressor, feature_cols: List[str]) -> pd.DataFrame:
    """
    Extracts and ranks Gini feature importances from the trained ensemble.
    
    Args:
        model (RandomForestRegressor): Trained regression model.
        feature_cols (List[str]): List of feature names.
        
    Returns:
        pd.DataFrame: Sorted DataFrame of feature importances.
    """
    importances = model.feature_importances_
    
    imp_df = pd.DataFrame({
        'Feature': feature_cols,
        'Importance_Weight': importances
    })
    
    # Sort descending
    imp_df = imp_df.sort_values(by='Importance_Weight', ascending=False).reset_index(drop=True)
    return imp_df


def main():
    """Main execution block of the pipeline."""
    print("="*70)
    print("WAR ECONOMIC IMPACT PREDICTOR - REGRESSION PIPELINE")
    print("="*70)
    
    # NOTE: Set the path to your dataset below for execution in a GitHub repository structure
    # Expected relative path inside a repo: "./data/cleaned_economic_wars_dataset.csv"
    dataset_path = r"C:\Users\gitma\Desktop\hw\ניתוח מאגרי מידע בלימודים\cleaned_economic_wars_dataset.csv"
    
    # 1. Data Preprocessing
    try:
        X, y, feature_names = load_and_preprocess_data(dataset_path)
        print(f"Dataset loaded successfully. Extracted {len(feature_names)} features for {len(X)} historical conflicts.")
    except Exception as e:
        print(f"Initialization Error: {e}")
        return
        
    # 2. Training and Evaluation
    print("\n--- Training Model & Extracting Metrics ---")
    rf_model, eval_metrics = train_and_evaluate_model(X, y)
    
    print("\n--> Evaluation Results:")
    print(f"    - Mean Squared Error (MSE):       {eval_metrics['mse']:.4f}")
    print(f"    - Root Mean Squared Error (RMSE): {eval_metrics['rmse']:.4f} percentage points")
    print(f"    - Mean Absolute Error (MAE):      {eval_metrics['mae']:.4f} percentage points")
    
    print("\n--> Baseline Predictor Comparison:")
    print(f"    - Baseline RMSE (Naive Mean):     {eval_metrics['rmse_baseline']:.4f} percentage points")
    print(f"    - Uncertainty Reduction vs Mean:  {eval_metrics['rmse_improvement_pct']:.2f}% improvement")
    
    # 3. Feature Importance Analysis
    print("\n--- Feature Importance Ranking ---")
    importance_df = analyze_feature_importance(rf_model, feature_names)
    
    for idx, row in importance_df.iterrows():
        feature = row['Feature']
        weight = row['Importance_Weight'] * 100
        
        # Add visual highlighting and academic descriptions for the primary drivers
        if 'Pre_War_GDP_Trend' in feature:
            print(f" 🏆 #{idx+1} {feature:<25} : {weight:>5.2f}%  (Primary Macroeconomic Buffer)")
        elif 'Casualties' in feature:
            print(f" 🚨 #{idx+1} {feature:<25} : {weight:>5.2f}%  (Human Destruction Scale)")
        else:
            print(f"    #{idx+1} {feature:<25} : {weight:>5.2f}%")
            
    print("\nPipeline execution completed successfully.")
    print("="*70)


if __name__ == "__main__":
    main()
