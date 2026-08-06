# War Economic Impact Predictor 🌍📉

A Machine Learning Regression pipeline designed to forecast the macroeconomic impact of warfare (Post-War GDP Growth) based on historical economic momentum, combat casualties, and conflict taxonomy.

## 🚀 Project Overview
This repository contains the complete Data Science lifecycle—from data ingestion and preprocessing to model training and visualization. We utilize a **Random Forest Regressor** to predict continuous post-war GDP impact, identifying that a nation's **pre-war macroeconomic momentum** serves as an overwhelming defensive buffer compared to the destructive scale of combat casualties.

## 📈 Visual Analytics
### 1. Actual vs. Predicted Regression Accuracy
![Actual vs Predicted Regression Accuracy](actual_vs_predicted_regression.png)

### 2. Strongest Predictors of Post-War Economic Impact
![Feature Importance](feature_importance.png)


## 📁 Repository Structure
* **`war_economic_impact_regression.py`**: The core, modular ML pipeline (Data Preprocessing, Train/Test Split, RandomForestRegressor, and Feature Importance extraction).
* **`build_strict_economic_wars_dataset.py` & `qa_validation.py`**: Scripts demonstrating our strict data engineering methodology, sourcing historical GDP via the World Bank API (`wbgapi`).
* **`cleaned_economic_wars_dataset.csv`**: The final verified dataset containing 97 modern conflict episodes.
* **`actual_vs_predicted_regression.png`**: Scatter plot evaluating model precision against perfect baseline (with vertical residual error stems).
* **`feature_impact_direction_plot.png`**: Analytical bar chart demonstrating the dominance of pre-war GDP trends (81.1%) over human combat attrition (9.1%).
* **`regression_predictions_comparison.csv`**: Detailed tabular view of model predictions vs actuals.

## ⚙️ How to Run
Ensure you have the required Python libraries installed:
```bash
pip install pandas numpy scikit-learn matplotlib seaborn
```
Execute the main pipeline:
```bash
python war_economic_impact_regression.py
```

## 📊 Data Dictionary & Lineage
* **`Casualties`**: Sourced from quantitative archival combat logs (Lehmann-Zhukov Military Engagement Scale), isolated specifically per intervening nation.
* **`War_on_Own_Soil`**: Boolean geographic flag matching the physical fighting location against participant nation sovereign identity.
* **`War_Type`**: Taxonomy dividing engagements into Civil vs. Interstate warfare (with external interventions explicitly coded as Interstate).
* **`Pre_War_GDP_Trend` & `Post_War_Impact`**: Annualized nominal GDP growth percentages fetched programmatically via the **World Bank API** (`NY.GDP.MKTP.CD`).

*Developed as a Final Academic Data Science Project.*
