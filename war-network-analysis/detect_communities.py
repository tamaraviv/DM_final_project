import os
import sys
import pandas as pd
import numpy as np
import networkx as nx
import networkx.algorithms.community as nx_comm
import matplotlib.pyplot as plt
from pyvis.network import Network
from datetime import datetime
import colorsys

# Define a palette of high-contrast, premium colors for visualization
COLOR_PALETTE = [
    "#58a6ff",  # Soft Blue
    "#ff7b72",  # Soft Red
    "#7ee787",  # Soft Green
    "#d2a8ff",  # Soft Purple
    "#ffa657",  # Soft Orange
    "#ff66cc",  # Soft Pink
    "#f0e68c",  # Khaki
    "#00ffff",  # Cyan
    "#e2e2e2",  # Light Grey
    "#bc8f8f",  # Rosy Brown
    "#20b2aa",  # Light Sea Green
    "#9370db",  # Medium Purple
]

def generate_hsl_color(index, total):
    """
    Generates a unique, premium hex color based on the community index.
    If the index exceeds the color palette, it dynamically generates a distinct
    vibrant color using HSL to RGB conversion (fully supported by Matplotlib and PyVis).
    """
    if index < len(COLOR_PALETTE):
        return COLOR_PALETTE[index]
    
    # Calculate HSL values: h in [0, 1], s = 0.8, l = 0.6
    h = (index * 360 / total) % 360 / 360.0
    r, g, b = colorsys.hls_to_rgb(h, 0.6, 0.8)
    return '#{:02x}{:02x}{:02x}'.format(int(r * 255), int(g * 255), int(b * 255))

def load_data_and_build_graph(csv_path):
    """
    Loads normalized conflicts from normalized_wars.csv and builds
    an undirected conflict graph where edge weights represent conflict counts.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Normalized CSV file not found at: {csv_path}")
        
    df = pd.read_csv(csv_path)
    G = nx.Graph()
    
    # Track conflict counts between country pairs
    for idx, row in df.iterrows():
        side_a = [c.strip() for c in str(row['Side_A_Normalized']).split(',') if c.strip()]
        side_b = [c.strip() for c in str(row['Side_B_Normalized']).split(',') if c.strip()]
        
        # Create links between opposing sides
        for a in side_a:
            G.add_node(a)
            for b in side_b:
                if a == b:
                    continue  # No self-loops
                G.add_node(b)
                if G.has_edge(a, b):
                    G[a][b]['weight'] += 1.0
                else:
                    G.add_edge(a, b, weight=1.0)
                    
    return G

def calculate_participation_coefficient(G, node_to_comm_id):
    """
    Calculates the Participation Coefficient (P_i) for each node:
    P_i = 1 - sum( (k_is / k_i) ^ 2 )
    where k_is is the number of links from node i to nodes in community s,
    and k_i is the total degree of node i.
    """
    part_coeff = {}
    for node in G.nodes():
        deg = G.degree(node)
        if deg == 0:
            part_coeff[node] = 0.0
            continue
            
        comm_counts = {}
        for neighbor in G.neighbors(node):
            comm_id = node_to_comm_id[neighbor]
            comm_counts[comm_id] = comm_counts.get(comm_id, 0) + 1
            
        sum_sq = sum((count / deg) ** 2 for count in comm_counts.values())
        part_coeff[node] = 1.0 - sum_sq
        
    return part_coeff

def analyze_communities(G):
    """
    Runs Louvain community detection and calculates node-level metrics:
    Community ID, Betweenness Centrality, Participation Coefficient, and Bridge status.
    """
    # Detect communities using Louvain
    # We pass weight='weight' to leverage conflict counts, seed=42 for reproducibility
    communities = list(nx_comm.louvain_communities(G, weight='weight', seed=42))
    
    # Calculate Modularity
    modularity = nx_comm.modularity(G, communities, weight='weight')
    
    # Sort communities by size (largest first) and map nodes
    communities = sorted(communities, key=len, reverse=True)
    node_to_comm_id = {}
    for comm_idx, comm in enumerate(communities):
        for node in comm:
            node_to_comm_id[node] = comm_idx
            
    # Calculate metrics
    betweenness = nx.betweenness_centrality(G, weight=None) # Structural betweenness (unweighted)
    weighted_betweenness = nx.betweenness_centrality(G, weight='weight') # Conflict path intensity
    part_coeff = calculate_participation_coefficient(G, node_to_comm_id)
    
    # Construct combined data
    countries_data = []
    for node in G.nodes():
        comm_id = node_to_comm_id[node]
        neighbors_comms = set(node_to_comm_id[nb] for nb in G.neighbors(node))
        
        # We classify a country as a "Geopolitical Bridge" if:
        # 1. It connects to 3 or more communities (diverse conflicts)
        # 2. It has a high Participation Coefficient (P_i >= 0.5)
        is_bridge = (part_coeff[node] >= 0.5) and (len(neighbors_comms) >= 3)
        
        countries_data.append({
            'Country': node,
            'Community_ID': comm_id + 1,  # 1-indexed for clarity
            'Degree': G.degree(node),
            'Participation_Coefficient': part_coeff[node],
            'Betweenness_Centrality': betweenness[node],
            'Weighted_Betweenness': weighted_betweenness[node],
            'Connected_Communities_Count': len(neighbors_comms),
            'Is_Bridge': is_bridge
        })
        
    df_countries = pd.DataFrame(countries_data).sort_values(by='Participation_Coefficient', ascending=False)
    
    # Construct community summary
    comm_summary_data = []
    for comm_idx, comm in enumerate(communities):
        comm_nodes = sorted(list(comm))
        # Find top 3 most connected nodes (hubs) in this community
        hubs = sorted(comm_nodes, key=lambda n: G.degree(n), reverse=True)[:3]
        comm_summary_data.append({
            'Community_ID': comm_idx + 1,
            'Size': len(comm),
            'Top_Hubs': ", ".join(hubs),
            'Countries': ", ".join(comm_nodes)
        })
        
    df_communities = pd.DataFrame(comm_summary_data)
    
    return df_countries, df_communities, modularity, node_to_comm_id

def calculate_community_layout(G, node_to_comm_id):
    """
    Calculates a 2D spring layout where intra-community edges are heavily weighted
    and inter-community edges are weakly weighted. This forces communities to cluster
    tightly together, while bridge nodes float in the spaces between them.
    """
    G_layout = G.copy()
    for u, v in G_layout.edges():
        if node_to_comm_id[u] == node_to_comm_id[v]:
            # Strong attraction within community to group them tightly
            G_layout[u][v]['layout_weight'] = 8.0 + G[u][v].get('weight', 1.0) * 2.0
        else:
            # Extremely weak attraction between communities to let them separate
            G_layout[u][v]['layout_weight'] = 0.01
            
    # Find the node with the highest degree to connect singletons to for layout purposes
    degrees = dict(G.degree())
    highest_degree_node = max(degrees, key=degrees.get) if degrees else None
    
    # Connect singletons (like Nigeria) to the main central hub with a very weak virtual edge
    # so they remain close to the other communities instead of floating to the edge of the canvas.
    for node in list(G_layout.nodes()):
        if G_layout.degree(node) == 0 and highest_degree_node and node != highest_degree_node:
            G_layout.add_edge(node, highest_degree_node, layout_weight=0.005)
            
    # Run spring layout using the layout graph and its layout weights
    # k controls optimal distance between nodes. A lower k allows tighter groups
    pos = nx.spring_layout(G_layout, weight='layout_weight', k=0.22, iterations=250, seed=42)
    return pos


def visualize_communities_pyvis(G, df_countries, node_to_comm_id, pos, output_path):
    """
    Generates a premium dark-themed interactive HTML visualization using PyVis.
    Nodes are colored by community, sized by Betweenness Centrality, and styled with 
    distinct borders for bridge countries.
    """
    net = Network(notebook=False, height="850px", width="100%", bgcolor="#0d1117", font_color="white")

    
    # Index country data for quick lookup
    metrics_lookup = df_countries.set_index('Country').to_dict('index')
    num_communities = len(set(node_to_comm_id.values()))
    
    max_betweenness = df_countries['Betweenness_Centrality'].max() if not df_countries.empty else 1.0
    if max_betweenness == 0:
        max_betweenness = 1.0
        
    for node in G.nodes():
        comm_id = node_to_comm_id[node]
        color = generate_hsl_color(comm_id, num_communities)
        
        info = metrics_lookup.get(node, {
            'Degree': G.degree(node), 'Participation_Coefficient': 0.0, 
            'Betweenness_Centrality': 0.0, 'Is_Bridge': False, 'Connected_Communities_Count': 0
        })
        
        # Node size based on Betweenness Centrality
        size = 8.0 + (info['Betweenness_Centrality'] / max_betweenness) * 25.0
        
        # Remove bridge prefix from node label to clear clutter, keep only country name
        label_prefix = ""
        
        # Construct rich tooltip HTML (retains background details on hover)
        tooltip = (
            f"<b>Country:</b> {node}<br>"
            f"<b>Community:</b> {comm_id + 1}<br>"
            f"<b>Conflict Partners:</b> {info['Degree']}<br>"
            f"<b>Participation Coeff (P<sub>v</sub>):</b> {info['Participation_Coefficient']:.3f}<br>"
            f"<b>Betweenness Centrality:</b> {info['Betweenness_Centrality']:.3f}<br>"
            f"<b>Connected Blocs:</b> {info['Connected_Communities_Count']}<br>"
            f"<b>Role:</b> {'Geopolitical Bridge Node' if info['Is_Bridge'] else 'Internal Bloc Node'}"
        )
        
        # Scale coordinates to PyVis space
        x_coord = float(pos[node][0]) * 3500
        y_coord = float(pos[node][1]) * 3500
        
        net.add_node(
            node,
            label=node,  # Simple clean node label
            title=tooltip,
            size=size,
            x=x_coord,
            y=y_coord,
            color={
                'background': color,
                'border': '#1f242c',  # Uniform border color
                'highlight': {
                    'background': '#ffdf7a',
                    'border': '#ffffff'
                }
            },
            borderWidth=1  # Uniform border width
        )
        
    # Add weighted edges with scaled thickness
    for u, v, data in G.edges(data=True):
        weight = data.get('weight', 1.0)
        width = 1.0 + np.log1p(weight) * 2.0
        
        net.add_edge(
            u,
            v,
            value=weight,
            width=width,
            title=f"{u} vs {v} ({int(weight)} conflicts)",
            color="#586069",  # Slate gray for conflict connections
            opacity=0.4
        )
        
    # Disable client-side physics so that positions are locked as pre-calculated
    options = """
    var options = {
      "physics": {
        "enabled": false
      },
      "interaction": {
        "hover": true,
        "navigationButtons": true,
        "keyboard": true,
        "tooltipDelay": 150
      },
      "nodes": {
        "font": {
          "size": 13,
          "face": "Outfit, Inter, sans-serif"
        }
      }
    }
    """
    net.set_options(options)
    net.save_graph(output_path)

def visualize_communities_matplotlib(G, df_countries, node_to_comm_id, pos, output_path):
    """
    Renders a high-resolution dark-themed static visualization of communities.
    Nodes are colored by community, sized by Participation Coefficient, and labelled.
    """
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(24, 18), dpi=200)

    
    # Map metrics for drawing
    metrics_lookup = df_countries.set_index('Country').to_dict('index')
    num_communities = len(set(node_to_comm_id.values()))
    
    # Assign a matplotlib color to each node based on its community ID,
    # and size them based on degree centrality (showing country importance without bridge inflation)
    node_colors = []
    node_sizes = []
    degree_dict = dict(G.degree())
    
    for node in G.nodes():
        comm_id = node_to_comm_id[node]
        node_colors.append(generate_hsl_color(comm_id, num_communities))
        
        # Node size scaled by degree centrality to highlight central hubs
        size = 60 + degree_dict[node] * 7.5
        node_sizes.append(size)
        
    # Draw edges
    edge_weights = [G[u][v]['weight'] for u, v in G.edges()]
    max_w = max(edge_weights) if edge_weights else 1
    edge_widths = [1.0 + (w / max_w) * 5.0 for w in edge_weights]
    
    nx.draw_networkx_edges(
        G, pos,
        edge_color='#484f58',  # Subtle dark gray edge color
        alpha=0.3,
        width=edge_widths,
        ax=ax
    )
    
    # Draw nodes with uniform borders
    nx.draw_networkx_nodes(
        G, pos,
        node_color=node_colors,
        node_size=node_sizes,
        alpha=0.9,
        edgecolors='#30363d',  # Uniform dark grey border
        linewidths=0.5,        # Uniform thin linewidth
        ax=ax
    )
    
    # Draw labels with background boxes for readability (no bridge prefix)
    labels = {node: node for node in G.nodes()}
    
    # Draw labels
    nx.draw_networkx_labels(
        G, pos,
        labels=labels,
        font_size=9,
        font_color='white',
        font_weight='bold',
        ax=ax,
        bbox=dict(boxstyle="round,pad=0.25", fc="#0d1117", ec="none", alpha=0.75)
    )
    
    # Title and Legend (updated to reflect community partition)
    ax.set_title("Conflict Bloc Communities (Louvain Modularity Partition)", 
                 fontsize=24, color='white', fontweight='bold', pad=30)
    
    # Add dummy scatter points for community legend
    legend_handles = []
    for c_id in range(num_communities):
        color = generate_hsl_color(c_id, num_communities)
        handle = ax.scatter([], [], color=color, s=100, label=f"Conflict Bloc {c_id + 1}")
        legend_handles.append(handle)
        
    ax.legend(handles=legend_handles, loc='upper right', frameon=True, facecolor='#161b22', edgecolor='#30363d', fontsize=12)
    ax.axis('off')
    
    plt.tight_layout()
    plt.savefig(output_path, bbox_inches='tight', facecolor='#0d1117')
    plt.close()

def main():
    print("="*75)
    print("   GEOPOLITICAL CONFLICT NETWORK - LOUVAIN COMMUNITY DETECTION   ")
    print(f"   Execution Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*75)
    
    # Define directories
    base_dir = os.path.dirname(os.path.abspath(__file__))
    normalized_csv = os.path.join(base_dir, "normalized_wars.csv")
    
    output_countries_csv = os.path.join(base_dir, "country_communities.csv")
    output_communities_csv = os.path.join(base_dir, "community_summary.csv")
    output_html = os.path.join(base_dir, "interactive_communities_graph.html")
    output_png = os.path.join(base_dir, "communities_graph.png")
    
    try:
        # Step 1: Load graph
        print("\n[1/5] Loading conflict data and building network graph...")
        G = load_data_and_build_graph(normalized_csv)
        print(f" -> Graph loaded successfully: {G.number_of_nodes()} countries, {G.number_of_edges()} conflict connections.")
        
        # Step 2: Run Community Detection
        print("\n[2/5] Running Louvain Community Detection algorithm...")
        df_countries, df_communities, modularity, node_to_comm_id = analyze_communities(G)
        print(f" -> Partition completed! Modularity score: {modularity:.4f}")
        print(f" -> Total communities (blocs) detected: {len(df_communities)}")
        
        # Step 3: Identify bridge nodes
        bridges = df_countries[df_countries['Is_Bridge'] == True]
        print(f" -> Geopolitical bridge countries identified: {len(bridges)}")
        for idx, row in bridges.head(8).iterrows():
            print(f"    - {row['Country']:<20} (Bloc {row['Community_ID']}, P_v={row['Participation_Coefficient']:.3f}, connects {row['Connected_Communities_Count']} blocs)")
            
        # Step 4: Export Data
        print("\n[4/5] Saving data reports to CSV...")
        try:
            df_countries.to_csv(output_countries_csv, index=False)
            print(f" -> Exported country metrics to:\n    {output_countries_csv}")
        except PermissionError:
            backup_csv = output_countries_csv.replace(".csv", "_backup.csv")
            print(f" -> [WARNING] Permission denied writing to {output_countries_csv} (likely open in Excel).")
            df_countries.to_csv(backup_csv, index=False)
            print(f"    Saved a backup copy to:\n    {backup_csv}")
            
        try:
            df_communities.to_csv(output_communities_csv, index=False)
            print(f" -> Exported community summaries to:\n    {output_communities_csv}")
        except PermissionError:
            backup_csv = output_communities_csv.replace(".csv", "_backup.csv")
            print(f" -> [WARNING] Permission denied writing to {output_communities_csv} (likely open in Excel).")
            df_communities.to_csv(backup_csv, index=False)
            print(f"    Saved a backup copy to:\n    {backup_csv}")
        
        # Step 5: Visualizations
        print("\n[5/5] Generating visualizations...")
        
        # Calculate community-clustered spring layout coordinates
        print(" -> Computing community-clustered spring layout...")
        pos = calculate_community_layout(G, node_to_comm_id)
        
        print(f" -> Creating interactive PyVis network HTML to:\n    {output_html}")
        visualize_communities_pyvis(G, df_countries, node_to_comm_id, pos, output_html)
        
        print(f" -> Creating high-resolution static PNG network plot to:\n    {output_png}")
        visualize_communities_matplotlib(G, df_countries, node_to_comm_id, pos, output_png)

        
        print("\n" + "="*75)
        print("   COMMUNITY DETECTION PIPELINE RUN COMPLETED SUCCESSFULLY!   ")
        print("="*75)
        
    except Exception as e:
        print(f"\n[ERROR] Community Detection pipeline failed: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
