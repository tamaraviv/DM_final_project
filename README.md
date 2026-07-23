# Geopolitical Conflict Analysis & Macroeconomic Impact Dashboard

This repository contains the Data Mining final project investigating the economic and political dimensions of international conflict. The project is split into two primary components: **Macroeconomic Impact Analysis** (focusing on the Yugoslav Wars) and **Geopolitical Conflict Network Analysis** (modeling conflict relations and blocs over the last 300 years).

---

## 📂 Repository Structure

The project is organized into two main folders:

### 1. [GDP Timeline Graph](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/GDP%20Timeline%20Graph)
Analyzes the economic consequences of the Yugoslav Wars (1991–2001) on neighboring countries and control groups between 1980 and 2010 using data from the World Bank World Development Indicators (WDI).
*   **[preprocess.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/GDP%20Timeline%20Graph/preprocess.py):** Cleans, pivots, reindexes, and interpolates (linear and forward/backward boundary fill) the indicators.
*   **[analysis.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/GDP%20Timeline%20Graph/analysis.py):** Implements statistical change point detection, clustering, regressor modeling, and saves outputs to a dynamic web dashboard.
*   **[plot_non_imputed.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/GDP%20Timeline%20Graph/plot_non_imputed.py):** Plots the original GDP growth timeline without any backfilled/imputed data to show genuine database start boundaries.
*   **[index.html](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/GDP%20Timeline%20Graph/index.html) & [style.css](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/GDP%20Timeline%20Graph/style.css):** A premium interactive HTML dashboard displaying research questions and generated plots.

### 2. [social graph network](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/social%20graph%20network)
Models direct combat actions between sovereign countries over the last 300 years as a graph network.
*   **[pipeline.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/social%20graph%20network/pipeline.py):** Data cleaning, sovereign-state normalization, and primary NetworkX graph construction.
*   **[main.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/social%20graph%20network/main.py):** Executes the pipeline and compiles network statistics (centralities, hubs).
*   **[detect_communities.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/social%20graph%20network/detect_communities.py):** Detects geopolitical conflict groups using Louvain Modularity partitioning.
*   **[detect_communities_gn.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/social%20graph%20network/detect_communities_gn.py):** Identifies divisions using the Girvan-Newman divisive algorithm.

---

## 📈 Component 1: Macroeconomic Impact Analysis

This component addresses four key research questions comparing 7 Neighboring countries (Austria, Bulgaria, Greece, Hungary, Italy, Romania, Slovenia) against 4 Control countries (Czech Republic, Germany, Poland, Slovakia).

### Research Questions (RQs)
1.  **RQ1: Shift in Economic Regimes**
    *   Uses **PELT (Pruned Exact Linear Time)** change point detection on GDP growth rates. It highlights exact years when countries transitioned between growth, stagnation, and post-war stability.
2.  **RQ2: Economic Profiles & Clustering**
    *   Applies **K-Means clustering** (projected onto 2D using Principal Component Analysis) and **Hierarchical Clustering** (Ward's linkage dendrogram) on aggregated features (FDI, trade, inflation, population growth, recovery rate). It reveals which countries had shared economic behaviors.
3.  **RQ3: Predictive Modeling of GDP Growth**
    *   Trains and compares **Linear Regression**, **Random Forest**, and **XGBoost** regressors. Features are ranked by Random Forest Importance Scores, showing that inflation and trade volume are the highest predictive drivers of GDP growth.
4.  **RQ4: Impact and Recovery Analysis**
    *   Formulates a unified **Economic Impact Score** integrating GDP drop, GDP per capita decline, trade drop, and war-period unemployment. Shows the post-war recovery trajectories (2002–2010).

---

## 🕸️ Component 2: Geopolitical Conflict Network Analysis

Models conflicts as nodes (sovereign states) and edges (conflicted engagements). The pipeline filters, cleans, and builds graphs.

### Network Metrics & Centrality
*   **Degree Centrality:** Identifies the most connected countries (countries involved in conflicts with the highest number of unique partners).
*   **Betweenness Centrality:** Identifies "Geopolitical Bridge Nodes"—countries that connect otherwise separate conflict blocs.
*   **Participation Coefficient ($P_v$):** Measures the distribution of a node's links across different communities to classify nodes as internal bloc nodes or cross-bloc connectors.

### Community Detection Algorithms
*   **Louvain Modularity Partitioning:** A heuristic method that groups countries into communities by maximizing modularity. It shows coalition and regional conflict clusters.
*   **Girvan-Newman Divisive Partitioning:** A divisive algorithm that iteratively deletes edges with high edge-betweenness centrality, splitting the network into sub-cliques.

---

## 🚀 How to Run the Project

### Prerequisites
Install the required packages:
```bash
pip install pandas numpy matplotlib seaborn networkx ruptures scikit-learn xgboost pyvis
```

### Running Macroeconomic Analysis
1.  Run the preprocessor to generate clean shifted datasets:
    ```bash
    python "GDP Timeline Graph/preprocess.py"
    ```
2.  Run the analysis pipeline to generate the metrics, JSON outputs, and the 10 static plots:
    ```bash
    python "GDP Timeline Graph/analysis.py"
    ```
3.  Plot the non-imputed version of the GDP timeline:
    ```bash
    python "GDP Timeline Graph/plot_non_imputed.py"
    ```
4.  Open the web dashboard:
    Open **[index.html](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/GDP%20Timeline%20Graph/index.html)** in any web browser to view the interactive application.

### Running Geopolitical Network Analysis
1.  Run the main network pipeline:
    ```bash
    python "social graph network/main.py"
    ```
2.  Run Louvain community detection:
    ```bash
    python "social graph network/detect_communities.py"
    ```
3.  Run Girvan-Newman community detection:
    ```bash
    python "social graph network/detect_communities_gn.py"
    ```
4.  Open the interactive networks:
    *   Conflict Network: **[interactive_wars_graph.html](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/social%20graph%20network/interactive_wars_graph.html)**
    *   Louvain Communities: **[interactive_communities_graph.html](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/social%20graph%20network/interactive_communities_graph.html)**
    *   Girvan-Newman Communities: **[interactive_communities_graph_gn.html](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/social%20graph%20network/interactive_communities_graph_gn.html)**
