import os
import sys
import pandas as pd
from datetime import datetime
from pipeline import (
    load_and_clean_data,
    filter_by_date,
    normalize_dataset,
    build_conflict_graph,
    calculate_analytics,
    visualize_pyvis,
    visualize_matplotlib
)

def main():
    print("="*60)
    print("  GEOPOLITICAL WAR-NETWORK PIPELINE (SOVEREIGN STATES ONLY)  ")
    print(f"  Execution Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)

    # File paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    input_csv = os.path.join(base_dir, "cleaned_wars_history.csv")
    cleaned_csv = os.path.join(base_dir, "cleaned_wars.csv")
    normalized_csv = os.path.join(base_dir, "normalized_wars.csv")
    edge_csv = os.path.join(base_dir, "direct_conflict_edges.csv")
    output_html = os.path.join(base_dir, "interactive_wars_graph.html")
    output_png = os.path.join(base_dir, "wars_graph.png")

    try:
        # Step 1: Load and clean raw dataset
        print("\n[1/6] Loading and cleaning raw dataset...")
        df_cleaned = load_and_clean_data(input_csv)
        print(f" -> Raw dataset cleaned. Loaded {len(df_cleaned)} conflicts with basic combatant splitting.")

        # Step 2: Date Filtering (last 300 years, relative to current year)
        print("\n[2/6] Filtering conflicts for the last 300 years (since 1726)...")
        df_filtered = filter_by_date(df_cleaned, num_years=300)
        print(f" -> Date filtering complete: {len(df_filtered)} conflicts.")

        # Step 3: Sovereign-State Normalization
        print("\n[3/6] Mapping historical entities to modern sovereign states...")
        df_normalized = normalize_dataset(df_filtered)
        print(f" -> Normalization complete: {len(df_normalized)} conflicts containing valid sovereign states on both sides.")

        # Step 4: Construct direct weighted graph
        print("\n[4/6] Constructing direct conflict network in NetworkX...")
        G = build_conflict_graph(df_normalized)
        print(f" -> Graph constructed: {G.number_of_nodes()} countries (nodes), {G.number_of_edges()} unique direct conflict pairs (edges).")

        # Step 5: Compute network analytics
        print("\n[5/6] Computing network analytics...")
        analytics = calculate_analytics(G)
        
        print("\n" + "="*50)
        print("                  NETWORK ANALYTICS SUMMARY              ")
        print("="*50)
        print(f"Total Modern Sovereign States (Nodes) : {G.number_of_nodes()}")
        print(f"Total Unique Direct Conflict Pairs (Edges): {G.number_of_edges()}")
        print(f"Number of Connected Components         : {analytics['num_components']}")
        print(f"Size of the Largest Connected Component: {analytics['largest_component_size']} countries")
        
        print("\n--- TOP 10 MOST CONNECTED COUNTRIES (Unique Partners) ---")
        for i, (country, deg) in enumerate(analytics['most_connected'][:10], 1):
            print(f"{i:2d}. {country:<25} : {deg} direct partners")
            
        print("\n--- TOP 10 HIGHEST DIRECT CONFLICT FREQUENCY COUNT ---")
        for i, (country, w_deg) in enumerate(analytics['most_conflicts'][:10], 1):
            print(f"{i:2d}. {country:<25} : {w_deg} total conflicts")
            
        print("\n--- TOP 10 GEOPOLITICAL HUBS (Degree Centrality) ---")
        for i, (country, cent) in enumerate(analytics['degree_centrality'][:10], 1):
            print(f"{i:2d}. {country:<25} : {cent:.3f}")
            
        print("\n--- TOP 10 GEOPOLITICAL BRIDGES (Betweenness Centrality) ---")
        for i, (country, cent) in enumerate(analytics['betweenness_centrality'][:10], 1):
            print(f"{i:2d}. {country:<25} : {cent:.3f}")
        print("="*50)

        # Step 6: Render Visualizations
        print("\n[6/6] Generating visualizations...")
        print(f" -> Rendering interactive HTML visualization to:\n    {output_html}")
        visualize_pyvis(G, output_html)
        
        print(f" -> Rendering static PNG plot to:\n    {output_png}")
        visualize_matplotlib(G, output_png)

        # Exports
        print("\nExporting datasets to CSV...")
        df_filtered.to_csv(cleaned_csv, index=False)
        print(f" -> Cleaned dataset saved to: {cleaned_csv}")
        
        df_normalized.to_csv(normalized_csv, index=False)
        print(f" -> Normalized dataset saved to: {normalized_csv}")
        
        # Save edge list
        edges_list = []
        for u, v, data in G.edges(data=True):
            edges_list.append({
                'Source': u,
                'Target': v,
                'Weight': int(data.get('weight', 1.0)),
                'Type': 'direct'
            })
        df_edges = pd.DataFrame(edges_list)
        df_edges.to_csv(edge_csv, index=False)
        print(f" -> Direct conflict edge list saved to: {edge_csv}")

        print("\n" + "="*60)
        print("  PIPELINE EXECUTED SUCCESSFULLY!  ")
        print("="*60)

    except Exception as e:
        print(f"\n[ERROR] Pipeline execution failed: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
