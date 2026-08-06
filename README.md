# Geopolitical Conflict Network Analysis (War Network Analysis)

This repository contains the Data Mining final project modeling and analyzing direct combat actions between sovereign countries over the last 300 years as a graph network.

* **Live Interactive World Map**: **[https://geopolitical-conflict-map-aviv.netlify.app](https://geopolitical-conflict-map-aviv.netlify.app)**

---

## 📂 Directory Structure

All files are located in the [war-network-analysis](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis) directory:
*   **[pipeline.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis/pipeline.py):** Data cleaning, sovereign-state normalization, and primary NetworkX graph construction.
*   **[main.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis/main.py):** Executes the pipeline and compiles network statistics (centralities, hubs).
*   **[detect_communities.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis/detect_communities.py):** Detects geopolitical conflict groups using Louvain Modularity partitioning.
*   **[detect_communities_gn.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis/detect_communities_gn.py):** Identifies divisions using the Girvan-Newman divisive algorithm.
*   **[generate_world_map.py](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis/generate_world_map.py):** Compiles node, edge, and community metadata with geographic centroids.
*   **[index.html](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis/index.html):** The Leaflet.js interactive world map dashboard containing quick links to the PyVis topology views.

---

## 🕸️ Network Metrics & Centrality

*   **Degree Centrality:** Identifies the most connected countries (countries involved in conflicts with the highest number of unique partners).
*   **Betweenness Centrality:** Identifies "Geopolitical Bridge Nodes"—countries that connect otherwise separate conflict blocs.
*   **Participation Coefficient ($P_v$):** Measures the distribution of a node's links across different communities to classify nodes as internal bloc nodes or cross-bloc connectors.

---

## 👥 Community Detection Algorithms

*   **Louvain Modularity Partitioning:** A heuristic method that groups countries into communities by maximizing modularity. It shows coalition and regional conflict clusters.
*   **Girvan-Newman Divisive Partitioning:** A divisive algorithm that iteratively deletes edges with high edge-betweenness centrality, splitting the network into sub-cliques.

---

## 🚀 How to Run the Project

### Prerequisites
Install the required packages:
```bash
pip install pandas numpy matplotlib networkx pyvis
```

### Running the Analysis
1.  **Extract and compile geographic coordinates**:
    ```bash
    python "war-network-analysis/generate_world_map.py"
    ```
2.  **Run the main analytics pipeline (centralities, hubs)**:
    ```bash
    python "war-network-analysis/main.py"
    ```
3.  **Run Louvain community detection**:
    ```bash
    python "war-network-analysis/detect_communities.py"
    ```
4.  **Run Girvan-Newman community detection**:
    ```bash
    python "war-network-analysis/detect_communities_gn.py"
    ```

### Interactive Networks (HTML)
*   **Interactive Geopolitical World Map**: Open [war-network-analysis/index.html](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis/index.html) in any browser.
*   **Raw Conflict Network**: Open [war-network-analysis/interactive_wars_graph.html](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis/interactive_wars_graph.html) in any browser.
*   **Louvain Communities**: Open [war-network-analysis/interactive_communities_graph.html](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis/interactive_communities_graph.html) in any browser.
*   **Girvan-Newman Communities**: Open [war-network-analysis/interactive_communities_graph_gn.html](file:///c:/Users/avivt/PycharmProjects/pythonLab1/dataMining/finalProject/war-network-analysis/interactive_communities_graph_gn.html) in any browser.
