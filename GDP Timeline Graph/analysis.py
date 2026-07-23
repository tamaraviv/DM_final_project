import pandas as pd
import numpy as np
import os
import json
import matplotlib.pyplot as plt
import seaborn as sns
import ruptures as rpt
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
import xgboost as xgb
from scipy.cluster.hierarchy import dendrogram, linkage

# Define groups
group_neighbors = ["Hungary", "Bulgaria", "Romania", "Austria", "Greece", "Italy", "Slovenia"]
group_controls = ["Czech Republic", "Poland", "Slovakia", "Germany"]
countries_all = group_neighbors + group_controls

# Premium dark theme styling
plt.style.use('dark_background')
plt.rcParams.update({
    'figure.facecolor': '#0f172a',
    'axes.facecolor': '#1e293b',
    'axes.edgecolor': '#334155',
    'grid.color': '#334155',
    'text.color': '#f8fafc',
    'axes.labelcolor': '#94a3b8',
    'xtick.color': '#94a3b8',
    'ytick.color': '#94a3b8',
    'font.family': 'sans-serif',
    'font.sans-serif': ['Helvetica', 'Arial', 'DejaVu Sans']
})

country_colors = {
    'Austria': '#38bdf8',         # Sky Blue
    'Bulgaria': '#f43f5e',        # Rose Red
    'Hungary': '#34d399',         # Emerald Green
    'Greece': '#fbbf24',          # Amber Yellow
    'Italy': '#c084fc',           # Light Purple
    'Romania': '#22d3ee',         # Cyan
    'Slovenia': '#a7f3d0',        # Teal
    'Czech Republic': '#f472b6',   # Pink
    'Germany': '#fb923c',         # Orange
    'Poland': '#94a3b8',          # Slate Grey
    'Slovakia': '#fca5a5'         # Light Red
}

def main():
    base_dir = r"c:\Users\avivt\PycharmProjects\pythonLab1\dataMining\finalProject\GDP Timeline Graph"
    wide_df_path = os.path.join(base_dir, "preprocessed_wide.csv")
    norm_df_path = os.path.join(base_dir, "normalized_wide.csv")
    
    # Load preprocessed datasets
    df = pd.read_csv(wide_df_path)
    df_norm = pd.read_csv(norm_df_path)
    
    # Define time periods
    # Pre-war: 1980-1990
    # War: 1991-2001
    # Post-war: 2002-2010
    
    # ----------------------------------------------------
    # RESEARCH QUESTION 1: Changes in Economic Patterns
    # ----------------------------------------------------
    print("Performing Research Question 1 Analysis (Change Point Detection & EDA)...")
    
    # Visualization 1: GDP Growth Time Series
    fig, ax = plt.subplots(figsize=(12, 6.5), facecolor='#0f172a')
    ax.set_facecolor('#1e293b')
    for country in countries_all:
        country_df = df[df["Country"] == country]
        ax.plot(country_df["Year"], country_df["GDP_growth"], marker='o', markersize=3.5,
                linewidth=1.8, color=country_colors[country], label=country)
                
    # Add vertical markers for Yugoslavia conflicts
    ax.axvline(1991, color='#ef4444', linestyle='--', linewidth=1.5, alpha=0.9, label='1991: Dissolution Begins')
    ax.axvline(1995, color='#f97316', linestyle='-.', linewidth=1.5, alpha=0.9, label='1995: Peak Conflict')
    ax.axvline(2001, color='#ef4444', linestyle=':', linewidth=1.5, alpha=0.9, label='2001: End of Conflicts')
    
    ax.set_title("GDP Growth Time Series (1980–2010) across Neighboring & Control Countries", fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel("Year", fontsize=11, labelpad=8)
    ax.set_ylabel("GDP Growth (%)", fontsize=11, labelpad=8)
    ax.grid(True, linestyle=':', alpha=0.5)
    ax.set_xlim(1980, 2010)
    ax.set_xticks(range(1980, 2011, 2))
    
    legend = ax.legend(loc='upper right', bbox_to_anchor=(1.0, 1.0), framealpha=0.8, facecolor='#1e293b', edgecolor='#334155')
    for text in legend.get_texts():
        text.set_color('#f8fafc')
        
    plt.tight_layout()
    v1_path = os.path.join(base_dir, "v1_gdp_growth_timeseries.png")
    fig.savefig(v1_path, dpi=300, facecolor='#0f172a')
    plt.close(fig)
    print(f"Saved Visualization 1 to: {v1_path}")
    
    # Change Point Detection (PELT & Binseg) per country
    change_points_results = {}
    print("\nRunning Change Point Detection (PELT) on GDP Growth...")
    
    # We will display Change Point Detection for each country in a grid of subplots (4x3)
    fig_cp, axes_cp = plt.subplots(4, 3, figsize=(15, 12), facecolor='#0f172a')
    axes_cp = axes_cp.flatten()
    
    for idx, country in enumerate(countries_all):
        ax_cp = axes_cp[idx]
        ax_cp.set_facecolor('#1e293b')
        c_df = df[df["Country"] == country].sort_values("Year")
        years = c_df["Year"].values
        growth = c_df["GDP_growth"].values
        
        # Apply PELT
        # We need a penalty that works nicely for 31 observations
        algo = rpt.Pelt(model="l2").fit(growth)
        # Using a penalty of 1.8 to capture significant changes
        breakpoints = algo.predict(pen=1.8)
        
        # Map breakpoints back to years (excluding the last endpoint)
        cp_years = [int(years[bp - 1]) for bp in breakpoints[:-1]]
        change_points_results[country] = cp_years
        print(f"  {country} change points at years: {cp_years}")
        
        # Plot country GDP growth
        ax_cp.plot(years, growth, color=country_colors[country], linewidth=1.5, label="GDP Growth")
        # Plot change points as vertical lines
        for cp_yr in cp_years:
            ax_cp.axvline(cp_yr, color='#eab308', linestyle='--', linewidth=1.2, alpha=0.85)
            # Add text label for change points
            ax_cp.text(cp_yr + 0.3, ax_cp.get_ylim()[0] + 0.1 * (ax_cp.get_ylim()[1] - ax_cp.get_ylim()[0]), 
                       str(cp_yr), color='#eab308', fontsize=8, fontweight='bold')
            
        ax_cp.set_title(country, fontsize=11, fontweight='bold', pad=8, color='#f8fafc')
        ax_cp.grid(True, linestyle=':', alpha=0.4)
        ax_cp.tick_params(labelsize=8)
        
    # Hide the unused 12th subplot
    axes_cp[-1].axis('off')
    
    fig_cp.suptitle("GDP Growth Change Point Detection (PELT) per Country", fontsize=15, fontweight='bold', color='#f8fafc', y=0.98)
    plt.tight_layout()
    v2_path = os.path.join(base_dir, "v2_change_point_detection.png")
    fig_cp.savefig(v2_path, dpi=300, facecolor='#0f172a')
    plt.close(fig_cp)
    print(f"Saved Visualization 2 to: {v2_path}")
    
    # Visualization 3: Before vs During vs After Comparison (Boxplots)
    # Define period groups
    df_box = df.copy()
    df_box["Period"] = pd.cut(
        df_box["Year"],
        bins=[1979, 1990, 2001, 2010],
        labels=["Pre-war\n(1980–1990)", "War Period\n(1991–2001)", "Post-war Recovery\n(2002–2010)"]
    )
    
    # Map countries to Group Types
    df_box["Group"] = df_box["Country"].apply(lambda x: "Neighbor (Group 1)" if x in group_neighbors else "Control (Group 2)")
    
    fig_box, ax_box = plt.subplots(figsize=(10, 6), facecolor='#0f172a')
    ax_box.set_facecolor('#1e293b')
    
    # Draw grouped boxplot
    sns.boxplot(
        data=df_box,
        x="Period",
        y="GDP_growth",
        hue="Group",
        palette={"Neighbor (Group 1)": "#f43f5e", "Control (Group 2)": "#38bdf8"},
        ax=ax_box,
        width=0.6,
        linewidth=1.5,
        flierprops={"marker": "x", "markeredgecolor": "#94a3b8", "markersize": 5}
    )
    
    ax_box.set_title("Distribution of GDP Growth across Three Historical Periods", fontsize=13, fontweight='bold', pad=15)
    ax_box.set_xlabel("Historical Period", fontsize=11, labelpad=8)
    ax_box.set_ylabel("GDP Growth (%)", fontsize=11, labelpad=8)
    ax_box.grid(True, axis='y', linestyle=':', alpha=0.5)
    
    legend_box = ax_box.legend(loc='lower left', framealpha=0.8, facecolor='#1e293b', edgecolor='#334155')
    for text in legend_box.get_texts():
        text.set_color('#f8fafc')
        
    plt.tight_layout()
    v3_path = os.path.join(base_dir, "v3_gdp_growth_periods_boxplots.png")
    fig_box.savefig(v3_path, dpi=300, facecolor='#0f172a')
    plt.close(fig_box)
    print(f"Saved Visualization 3 to: {v3_path}")
    
    # ----------------------------------------------------
    # RESEARCH QUESTION 2: Country Clustering
    # ----------------------------------------------------
    print("\nPerforming Research Question 2 Analysis (Clustering)...")
    
    # Create country-level aggregated features
    country_features = []
    
    for country in countries_all:
        c_df = df[df["Country"] == country]
        
        # Subsets for periods
        c_pre = c_df[(c_df["Year"] >= 1980) & (c_df["Year"] <= 1990)]
        c_war = c_df[(c_df["Year"] >= 1991) & (c_df["Year"] <= 2001)]
        c_post = c_df[(c_df["Year"] >= 2002) & (c_df["Year"] <= 2010)]
        
        # Aggregations
        gdp_growth_pre = c_pre["GDP_growth"].mean()
        gdp_growth_war = c_war["GDP_growth"].mean()
        gdp_growth_post = c_post["GDP_growth"].mean()
        
        avg_inflation = c_df["Inflation"].mean()
        avg_trade = c_df["Trade"].mean()
        avg_fdi = c_df["FDI"].mean()
        
        avg_pop_growth = c_df["Population_growth"].mean()
        
        # GDP Recovery Rate: Post-war growth minus War-period growth
        recovery_rate = gdp_growth_post - gdp_growth_war
        
        country_features.append({
            "Country": country,
            "GDP_growth_pre": gdp_growth_pre,
            "GDP_growth_war": gdp_growth_war,
            "GDP_growth_post": gdp_growth_post,
            "Inflation": avg_inflation,
            "Trade": avg_trade,
            "FDI": avg_fdi,
            "Population_growth": avg_pop_growth,
            "GDP_recovery_rate": recovery_rate
        })
        
    df_country_agg = pd.DataFrame(country_features)
    
    # Standardize the features
    feature_cols = [
        "GDP_growth_pre", "GDP_growth_war", "GDP_growth_post",
        "Inflation", "Trade", "FDI", "Population_growth", "GDP_recovery_rate"
    ]
    
    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(df_country_agg[feature_cols])
    
    # Run K-Means for K=2, 3, 4 and print Silhouette Scores & Davies-Bouldin
    from sklearn.metrics import silhouette_score, davies_bouldin_score
    
    cluster_metrics = {}
    print("Evaluating K-Means Clustering on Country Features:")
    for k in [2, 3, 4]:
        kmeans_temp = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels_temp = kmeans_temp.fit_predict(scaled_features)
        sil = silhouette_score(scaled_features, labels_temp)
        db = davies_bouldin_score(scaled_features, labels_temp)
        cluster_metrics[k] = {"Silhouette": float(sil), "Davies_Bouldin": float(db)}
        print(f"  K = {k}: Silhouette Score = {sil:.4f}, Davies-Bouldin Index = {db:.4f}")
        
    # Let's select K = 3 as the default cluster size for visualization
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    cluster_labels = kmeans.fit_predict(scaled_features)
    df_country_agg["Cluster"] = cluster_labels
    
    # Visualization 4: PCA + KMeans
    pca = PCA(n_components=2)
    pca_coords = pca.fit_transform(scaled_features)
    df_country_agg["PC1"] = pca_coords[:, 0]
    df_country_agg["PC2"] = pca_coords[:, 1]
    
    fig_pca, ax_pca = plt.subplots(figsize=(10, 7), facecolor='#0f172a')
    ax_pca.set_facecolor('#1e293b')
    
    cluster_colors = {0: '#38bdf8', 1: '#f43f5e', 2: '#eab308'}
    cluster_names = {0: "Cluster 1", 1: "Cluster 2", 2: "Cluster 3"}
    
    for cluster_val in sorted(df_country_agg["Cluster"].unique()):
        clust_df = df_country_agg[df_country_agg["Cluster"] == cluster_val]
        ax_pca.scatter(
            clust_df["PC1"], clust_df["PC2"],
            color=cluster_colors[cluster_val], s=120, edgecolors='#f8fafc',
            linewidths=1.2, label=cluster_names[cluster_val], alpha=0.9
        )
        
        # Add labels to points
        for idx, row in clust_df.iterrows():
            ax_pca.text(
                row["PC1"] + 0.08, row["PC2"] + 0.05, row["Country"],
                color='#f8fafc', fontsize=9, fontweight='bold'
            )
            
    ax_pca.set_title("K-Means Clustering of Countries (PCA Projection, K=3)", fontsize=13, fontweight='bold', pad=15)
    ax_pca.set_xlabel(f"Principal Component 1 ({pca.explained_variance_ratio_[0]*100:.1f}% Variance Explained)", fontsize=10)
    ax_pca.set_ylabel(f"Principal Component 2 ({pca.explained_variance_ratio_[1]*100:.1f}% Variance Explained)", fontsize=10)
    ax_pca.grid(True, linestyle=':', alpha=0.4)
    
    legend_pca = ax_pca.legend(loc='best', framealpha=0.8, facecolor='#1e293b', edgecolor='#334155')
    for text in legend_pca.get_texts():
        text.set_color('#f8fafc')
        
    plt.tight_layout()
    v4_path = os.path.join(base_dir, "v4_clustering_pca_kmeans.png")
    fig_pca.savefig(v4_path, dpi=300, facecolor='#0f172a')
    plt.close(fig_pca)
    print(f"Saved Visualization 4 to: {v4_path}")
    
    # Visualization 5: Hierarchical Clustering Dendrogram
    fig_dend, ax_dend = plt.subplots(figsize=(10, 6.5), facecolor='#0f172a')
    ax_dend.set_facecolor('#1e293b')
    
    # Hierarchical clustering link matrix
    linked = linkage(scaled_features, method='ward')
    
    dendrogram(
        linked,
        labels=df_country_agg["Country"].values,
        orientation='top',
        distance_sort='descending',
        show_leaf_counts=True,
        color_threshold=3.5,
        ax=ax_dend,
        above_threshold_color='#94a3b8'
    )
    
    ax_dend.set_title("Hierarchical Clustering Dendrogram (Ward's Linkage)", fontsize=13, fontweight='bold', pad=15)
    ax_dend.set_ylabel("Ward Distance", fontsize=10)
    ax_dend.grid(True, axis='y', linestyle=':', alpha=0.4)
    ax_dend.tick_params(axis='x', rotation=45, labelsize=9)
    
    plt.tight_layout()
    v5_path = os.path.join(base_dir, "v5_clustering_dendrogram.png")
    fig_dend.savefig(v5_path, dpi=300, facecolor='#0f172a')
    plt.close(fig_dend)
    print(f"Saved Visualization 5 to: {v5_path}")
    
    # Visualization 6: Country Feature Heatmap
    # Normalize features in [0, 1] range first for heatmap visualization contrast
    heatmap_scaler = MinMaxScaler()
    heatmap_features = heatmap_scaler.fit_transform(df_country_agg[feature_cols])
    
    df_heatmap = pd.DataFrame(heatmap_features, columns=[
        "GDP Pre-war", "GDP War", "GDP Post-war", "Inflation", "Trade", "FDI", "Pop Growth", "Recovery Rate"
    ])
    df_heatmap.index = df_country_agg["Country"]
    
    fig_heat, ax_heat = plt.subplots(figsize=(11, 7), facecolor='#0f172a')
    ax_heat.set_facecolor('#1e293b')
    
    sns.heatmap(
        df_heatmap,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        linewidths=0.8,
        linecolor='#334155',
        cbar_kws={'label': 'Normalized Scale [0, 1]'},
        ax=ax_heat
    )
    
    ax_heat.set_title("Country Economic Profiles - Normalized Feature Heatmap", fontsize=13, fontweight='bold', pad=15)
    ax_heat.set_xlabel("Economic & Demographic Indicators", fontsize=11, labelpad=8)
    ax_heat.set_ylabel("Countries", fontsize=11, labelpad=8)
    
    # Adjust tick labels for clarity
    plt.xticks(rotation=30, ha='right')
    plt.tight_layout()
    v6_path = os.path.join(base_dir, "v6_country_feature_heatmap.png")
    fig_heat.savefig(v6_path, dpi=300, facecolor='#0f172a')
    plt.close(fig_heat)
    print(f"Saved Visualization 6 to: {v6_path}")
    
    # ----------------------------------------------------
    # RESEARCH QUESTION 3: Regression & Feature Importance
    # ----------------------------------------------------
    print("\nPerforming Research Question 3 Analysis (Regression)...")
    
    # We will build regression models on the entire time-series data
    # Target variable: GDP_growth
    # Features: Inflation, Trade, FDI, Population_growth, Unemployment, GDP_per_capita, Military_Expenditure
    reg_features = ["Inflation", "Trade", "FDI", "Population_growth", "Unemployment", "GDP_per_capita", "Military_Expenditure"]
    
    X = df[reg_features]
    y = df["GDP_growth"]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train models
    # 1. Linear Regression
    lr = LinearRegression()
    lr.fit(X_train, y_train)
    lr_pred = lr.predict(X_test)
    
    # 2. Random Forest Regression
    rf = RandomForestRegressor(n_estimators=150, random_state=42)
    rf.fit(X_train, y_train)
    rf_pred = rf.predict(X_test)
    
    # 3. XGBoost
    xg_reg = xgb.XGBRegressor(n_estimators=100, learning_rate=0.08, max_depth=4, random_state=42)
    xg_reg.fit(X_train, y_train)
    xg_pred = xg_reg.predict(X_test)
    
    # Calculate evaluation metrics
    from sklearn.metrics import root_mean_squared_error, mean_absolute_error, r2_score
    
    def get_metrics(y_true, y_pred):
        rmse = root_mean_squared_error(y_true, y_pred)
        mae = mean_absolute_error(y_true, y_pred)
        r2 = r2_score(y_true, y_pred)
        return {"RMSE": float(rmse), "MAE": float(mae), "R2": float(r2)}
        
    lr_metrics = get_metrics(y_test, lr_pred)
    rf_metrics = get_metrics(y_test, rf_pred)
    xg_metrics = get_metrics(y_test, xg_pred)
    
    print("Linear Regression Test Metrics:")
    print(f"  RMSE: {lr_metrics['RMSE']:.4f}, MAE: {lr_metrics['MAE']:.4f}, R2: {lr_metrics['R2']:.4f}")
    print("Random Forest Test Metrics:")
    print(f"  RMSE: {rf_metrics['RMSE']:.4f}, MAE: {rf_metrics['MAE']:.4f}, R2: {rf_metrics['R2']:.4f}")
    print("XGBoost Test Metrics:")
    print(f"  RMSE: {xg_metrics['RMSE']:.4f}, MAE: {xg_metrics['MAE']:.4f}, R2: {xg_metrics['R2']:.4f}")
    
    # Visualization 7: Actual vs Predicted GDP Growth (Random Forest)
    fig_reg, ax_reg = plt.subplots(figsize=(8, 8), facecolor='#0f172a')
    ax_reg.set_facecolor('#1e293b')
    
    # Scatter plot
    ax_reg.scatter(y_test, rf_pred, color='#38bdf8', s=45, alpha=0.75, edgecolors='#1e293b', label="Random Forest Predictions")
    
    # Diagonal y=x line
    min_val = min(y_test.min(), rf_pred.min())
    max_val = max(y_test.max(), rf_pred.max())
    ax_reg.plot([min_val, max_val], [min_val, max_val], color='#ef4444', linestyle='--', linewidth=1.5, label="Perfect Prediction (y=x)")
    
    ax_reg.set_title("Actual vs. Predicted GDP Growth (Test Set)", fontsize=13, fontweight='bold', pad=15)
    ax_reg.set_xlabel("Actual GDP Growth (%)", fontsize=11)
    ax_reg.set_ylabel("Predicted GDP Growth (%)", fontsize=11)
    ax_reg.grid(True, linestyle=':', alpha=0.4)
    ax_reg.legend(loc='upper left', framealpha=0.8, facecolor='#1e293b', edgecolor='#334155')
    
    plt.tight_layout()
    v7_path = os.path.join(base_dir, "v7_regression_actual_vs_predicted.png")
    fig_reg.savefig(v7_path, dpi=300, facecolor='#0f172a')
    plt.close(fig_reg)
    print(f"Saved Visualization 7 to: {v7_path}")
    
    # Visualization 8: Feature Importance
    fig_fi, ax_fi = plt.subplots(figsize=(9, 6), facecolor='#0f172a')
    ax_fi.set_facecolor('#1e293b')
    
    importances = rf.feature_importances_
    indices = np.argsort(importances)[::-1]
    sorted_features = [reg_features[i] for i in indices]
    sorted_importances = importances[indices]
    
    sns.barplot(
        x=sorted_importances,
        y=sorted_features,
        palette="viridis",
        hue=sorted_features,
        legend=False,
        ax=ax_fi
    )
    
    ax_fi.set_title("Feature Importances in Predicting GDP Growth (Random Forest)", fontsize=13, fontweight='bold', pad=15)
    ax_fi.set_xlabel("Importance Score", fontsize=11)
    ax_fi.grid(True, axis='x', linestyle=':', alpha=0.4)
    
    plt.tight_layout()
    v8_path = os.path.join(base_dir, "v8_regression_feature_importance.png")
    fig_fi.savefig(v8_path, dpi=300, facecolor='#0f172a')
    plt.close(fig_fi)
    print(f"Saved Visualization 8 to: {v8_path}")
    
    # ----------------------------------------------------
    # RESEARCH QUESTION 4: Economic Impact and Recovery
    # ----------------------------------------------------
    print("\nPerforming Research Question 4 Analysis (Impact & Recovery)...")
    
    # Create Economic Impact Score
    # We combine 4 metrics for 1991-2001 vs 1980-1990:
    # 1. GDP Growth decline: avg_pre - avg_war
    # 2. GDPPC decline %: (avg_gdppc_pre - avg_gdppc_war) / avg_gdppc_pre
    # 3. Trade % GDP decline: avg_trade_pre - avg_trade_war
    # 4. Unemployment increase (since pre-war is backfilled, we just use the war period average unemployment rate directly)
    
    impact_data = []
    for country in countries_all:
        c_df = df[df["Country"] == country]
        c_pre = c_df[(c_df["Year"] >= 1980) & (c_df["Year"] <= 1990)]
        c_war = c_df[(c_df["Year"] >= 1991) & (c_df["Year"] <= 2001)]
        
        gdp_growth_decline = c_pre["GDP_growth"].mean() - c_war["GDP_growth"].mean()
        
        gdppc_pre = c_pre["GDP_per_capita"].mean()
        gdppc_war = c_war["GDP_per_capita"].mean()
        gdppc_decline_pct = (gdppc_pre - gdppc_war) / gdppc_pre if gdppc_pre > 0 else 0
        
        trade_decline = c_pre["Trade"].mean() - c_war["Trade"].mean()
        
        unemployment_war = c_war["Unemployment"].mean()
        
        impact_data.append({
            "Country": country,
            "Group": "Neighbor" if country in group_neighbors else "Control",
            "gdp_decline": gdp_growth_decline,
            "gdppc_decline_pct": gdppc_decline_pct,
            "trade_decline": trade_decline,
            "unemployment_war": unemployment_war
        })
        
    df_impact = pd.DataFrame(impact_data)
    
    # Normalize each metric to [0, 1] (higher score = worse negative impact)
    norm_impact = df_impact.copy()
    impact_metric_cols = ["gdp_decline", "gdppc_decline_pct", "trade_decline", "unemployment_war"]
    
    impact_scaler = MinMaxScaler()
    norm_impact[impact_metric_cols] = impact_scaler.fit_transform(df_impact[impact_metric_cols])
    
    # Final Impact Score: average of the 4 normalized metrics
    df_impact["Impact_Score"] = norm_impact[impact_metric_cols].mean(axis=1)
    df_impact_sorted = df_impact.sort_values("Impact_Score", ascending=False).reset_index(drop=True)
    
    print("\nEconomic Impact Score Ranking (Higher = Worse Impacted):")
    for idx, row in df_impact_sorted.iterrows():
        print(f"  {idx + 1}. {row['Country']} ({row['Group']}): {row['Impact_Score']:.4f}")
        
    # Visualization 9: Impact Ranking
    fig_imp, ax_imp = plt.subplots(figsize=(10, 6.5), facecolor='#0f172a')
    ax_imp.set_facecolor('#1e293b')
    
    sns.barplot(
        data=df_impact_sorted,
        x="Impact_Score",
        y="Country",
        hue="Group",
        palette={"Neighbor": "#f43f5e", "Control": "#38bdf8"},
        dodge=False,
        ax=ax_imp
    )
    
    ax_imp.set_title("Economic Impact Score Ranking (War Period: 1991–2001)", fontsize=13, fontweight='bold', pad=15)
    ax_imp.set_xlabel("Impact Score (Normalized [0, 1])", fontsize=11)
    ax_imp.set_ylabel("Country", fontsize=11)
    ax_imp.grid(True, axis='x', linestyle=':', alpha=0.4)
    
    legend_imp = ax_imp.legend(title="Country Group", loc='lower right', framealpha=0.8, facecolor='#1e293b', edgecolor='#334155')
    legend_imp.get_title().set_color('#94a3b8')
    for text in legend_imp.get_texts():
        text.set_color('#f8fafc')
        
    plt.tight_layout()
    v9_path = os.path.join(base_dir, "v9_impact_ranking.png")
    fig_imp.savefig(v9_path, dpi=300, facecolor='#0f172a')
    plt.close(fig_imp)
    print(f"Saved Visualization 9 to: {v9_path}")
    
    # Visualization 10: Recovery Comparison
    # Line chart for years 2002 to 2010
    df_recovery = df[(df["Year"] >= 2001) & (df["Year"] <= 2010)].copy()
    # Shift Year so it shows "Years after 2001"
    df_recovery["Years_After_2001"] = df_recovery["Year"] - 2001
    
    fig_rec, ax_rec = plt.subplots(figsize=(12, 6.5), facecolor='#0f172a')
    ax_rec.set_facecolor('#1e293b')
    
    for country in countries_all:
        country_df = df_recovery[df_recovery["Country"] == country].sort_values("Years_After_2001")
        ax_rec.plot(
            country_df["Years_After_2001"], country_df["GDP_growth"],
            marker='o', markersize=3.5, linewidth=1.8,
            color=country_colors[country], label=country
        )
        
    ax_rec.set_title("Post-War GDP Growth Recovery Trajectories (2002–2010)", fontsize=13, fontweight='bold', pad=15)
    ax_rec.set_xlabel("Years After Conflict (0 = 2001, 9 = 2010)", fontsize=11, labelpad=8)
    ax_rec.set_ylabel("GDP Growth (%)", fontsize=11, labelpad=8)
    ax_rec.grid(True, linestyle=':', alpha=0.4)
    ax_rec.set_xlim(0, 9)
    ax_rec.set_xticks(range(0, 10))
    
    legend_rec = ax_rec.legend(loc='lower right', framealpha=0.8, facecolor='#1e293b', edgecolor='#334155')
    for text in legend_rec.get_texts():
        text.set_color('#f8fafc')
        
    plt.tight_layout()
    v10_path = os.path.join(base_dir, "v10_recovery_comparison.png")
    fig_rec.savefig(v10_path, dpi=300, facecolor='#0f172a')
    plt.close(fig_rec)
    print(f"Saved Visualization 10 to: {v10_path}")
    
    # ----------------------------------------------------
    # EXPORT RESULTS TO JSON FOR WEB DASHBOARD
    # ----------------------------------------------------
    print("\nExporting analysis results to JSON...")
    
    # Format cluster metrics for JSON serialization
    # K-means centers / country lists
    clusters_output = {}
    for cluster_val in sorted(df_country_agg["Cluster"].unique()):
        clust_countries = df_country_agg[df_country_agg["Cluster"] == cluster_val]["Country"].tolist()
        clusters_output[f"Cluster_{cluster_val + 1}"] = clust_countries
        
    # Impact list sorted
    impact_output = []
    for idx, row in df_impact_sorted.iterrows():
        impact_output.append({
            "rank": idx + 1,
            "country": row["Country"],
            "group": row["Group"],
            "impact_score": round(float(row["Impact_Score"]), 4),
            "gdp_decline": round(float(row["gdp_decline"]), 2),
            "unemployment_war": round(float(row["unemployment_war"]), 2)
        })
        
    analysis_results = {
        "change_points": change_points_results,
        "clustering": {
            "metrics": cluster_metrics,
            "best_k": 3,
            "assignments": clusters_output
        },
        "regression": {
            "linear_regression": lr_metrics,
            "random_forest": rf_metrics,
            "xgboost": xg_metrics,
            "feature_importance": dict(zip(sorted_features, [round(float(x), 4) for x in sorted_importances]))
        },
        "impact_ranking": impact_output
    }
    
    output_results_path = os.path.join(base_dir, "analysis_results.json")
    with open(output_results_path, "w") as f:
        json.dump(analysis_results, f, indent=2)
    print(f"Saved analysis results JSON to: {output_results_path}")
    
    # Create JS wrapper file for CORS-free dashboard loading
    output_js_path = os.path.join(base_dir, "analysis_results.js")
    with open(output_js_path, "w") as f:
        f.write("// Auto-generated analysis results for CORS-free loading\n")
        f.write("window.analysisResults = ")
        json.dump(analysis_results, f, indent=2)
        f.write(";\n")
    print(f"Saved analysis results JS to: {output_js_path}")
    
    print("\nData Mining Analysis Pipeline completed successfully!")

if __name__ == "__main__":
    main()
