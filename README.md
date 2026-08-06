# Geopolitical Conflict & War Economic Impact Analysis

This repository contains the Data Mining and Network Analysis project investigating international military conflicts, structural state relations, and their macroeconomic impacts. The project is organized around three primary research problems.

---

## 1. Geopolitical Conflict Social Graph

This component models historical military engagements over the last 300 years as a social graph. Sovereign states are represented as nodes, and direct combat actions are represented as edges (weighted by combat frequency).

*   **Interactive Demo Portal**: **[https://geopolitical-conflict-map-aviv.netlify.app](https://geopolitical-conflict-map-aviv.netlify.app)**

### Visualizations & Community Detection
We apply modularity-based community detection algorithms (Louvain Modularity and Girvan-Newman) to isolate conflict blocs and coalitions:
1.  **Community Topology Graph**: An abstract network view using Vis.js where nodes are clustered and colored by their detected community, highlighting international alliances.
2.  **Geographic World Map Visualization**: Projects the detected communities onto a Leaflet.js interactive map. Country boundaries are filled with modular community colors, allowing geographic exploration of geopolitical blocs.

*All dashboard scripts and data are located in the [war-network-analysis](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis) folder.*

---

## 2. Triangle Detection (Triadic Closure)

We analyze the conflict graph to evaluate the principles of **Triadic Closure** and **Structural Balance** (e.g., whether the "enemy of my enemy is my friend"). If Country A is in conflict with Country B, and Country B is in conflict with Country C, we evaluate whether A and C tend to fight (closed triangle) or remain without direct conflict (open triangle).

### Findings & Results
*   **Total Network Scale**: 1,077 nodes (combatant entities) and 1,342 edges.
*   **Clustering Coefficient (Transitivity)**: **0.029** (2.9% global probability of triadic closure).
*   **Triad Counts**: Out of 42,358 potential triadic relationships, **1,209 (2.9%)** are closed, while **41,149 (97.1%)** remain open.
*   **Interpretation**: The extremely low triadic closure rate strongly supports the structural balance hypothesis—states sharing a common adversary rarely engage in direct combat with each other.

*The script and analysis can be run using the [triadic_analist](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/triadic_analist) file.*

---

## 3. GDP Prediction During Wars

This component employs supervised machine learning to predict the macroeconomic impact of warfare (annualized Post-War GDP Growth) based on pre-war economic momentum, casualties, physical theater of war, and conflict classification (Civil vs. Interstate).

### Findings & Results
*   **Dataset**: 97 historical conflict episodes with programmatic GDP lineage via the World Bank API.
*   **Model Accuracy**: A Random Forest Regressor achieves a Root Mean Squared Error (RMSE) of **15.86%**, which represents a **29.54% improvement** in uncertainty reduction over the naive baseline model (22.50%).
*   **Feature Importance Ranking**:
    1.  **Pre-War GDP Trend (81.13%)**: Serves as the primary defensive buffer; a nation's pre-conflict economic momentum overwhelmingly predicts post-war economic resilience.
    2.  **Casualties (9.08%)**: The human scale of conflict acts as the second-highest driver.
    3.  **Conflict Taxonomy / Geography (9.79% combined)**: Civil vs. Interstate classifications and whether the war was fought on own soil play minor roles.

*All code, datasets, and plots are located in the [gdp_prediction](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/gdp_prediction) folder.*

---

## 🚀 Setup & Execution

### Prerequisites
Install the required packages:
```bash
pip install pandas numpy networkx pyvis scikit-learn matplotlib seaborn
```

### Running the Analysis
*   **Social Graph & World Map Compilation**:
    ```bash
    python "war-network-analysis/generate_world_map.py"
    ```
*   **Triadic Closure / Triangle Detection**:
    ```bash
    python triadic_analist
    ```
*   **GDP War Impact Regression**:
    ```bash
    python "gdp_prediction/war_economic_impact_regression.py"
    ```
