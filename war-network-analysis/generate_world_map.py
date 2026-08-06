import os
import pandas as pd
import numpy as np
import json

# Extensive mapping of country centroids
COUNTRY_CENTROIDS = {
    "United States": [37.0902, -95.7129],
    "United Kingdom": [55.3781, -3.4360],
    "Germany": [51.1657, 10.4515],
    "France": [46.2276, 2.2137],
    "Spain": [40.4637, -3.7492],
    "Italy": [41.8719, 12.5674],
    "Russia": [61.5240, 105.3188],
    "China": [35.8617, 104.1954],
    "Japan": [36.2048, 138.2529],
    "India": [20.5937, 78.9629],
    "Turkey": [38.9637, 35.2433],
    "Iran": [32.4279, 53.6880],
    "Egypt": [26.8206, 30.8025],
    "Iraq": [33.2232, 43.6793],
    "Saudi Arabia": [23.8859, 45.0792],
    "Israel": [31.0461, 34.8516],
    "Vietnam": [14.0583, 108.2772],
    "North Korea": [40.3399, 127.5101],
    "South Korea": [35.9078, 127.7669],
    "Canada": [56.1304, -106.3468],
    "Australia": [-25.2744, 133.7751],
    "South Africa": [-30.5595, 22.9375],
    "Algeria": [28.0339, 1.6596],
    "Libya": [26.3351, 17.2283],
    "Ethiopia": [9.1450, 40.4897],
    "Sudan": [12.8628, 30.2176],
    "Somalia": [5.1521, 46.1996],
    "Afghanistan": [33.9391, 67.7100],
    "Pakistan": [30.3753, 69.3451],
    "Myanmar": [21.9162, 95.9560],
    "Thailand": [15.8700, 100.9925],
    "Philippines": [12.8797, 121.7740],
    "Indonesia": [-0.7893, 113.9213],
    "Cuba": [21.5218, -77.7812],
    "Mexico": [23.6345, -102.5528],
    "Brazil": [-14.2350, -51.9253],
    "Argentina": [-38.4161, -63.6167],
    "Colombia": [4.5709, -74.2973],
    "Venezuela": [6.4238, -66.5897],
    "Peru": [-9.1900, -75.0152],
    "Bolivia": [-16.2902, -63.5887],
    "Chile": [-35.6751, -71.5430],
    "Ecuador": [-1.8312, -78.1834],
    "Paraguay": [-23.4425, -58.4438],
    "Uruguay": [-32.5228, -55.7658],
    "Austria": [47.5162, 14.5501],
    "Hungary": [47.1625, 19.5033],
    "Bulgaria": [42.7339, 25.4858],
    "Romania": [45.9432, 24.9668],
    "Greece": [39.0742, 21.8243],
    "Albania": [41.1533, 20.1683],
    "Croatia": [45.1000, 15.2000],
    "Slovenia": [46.1512, 14.9955],
    "Serbia": [44.0165, 21.0059],
    "Bosnia and Herzegovina": [43.9159, 17.6791],
    "Montenegro": [42.7087, 19.3744],
    "North Macedonia": [41.6086, 21.7453],
    "Kosovo": [42.6026, 20.9030],
    "Czech Republic": [49.8175, 15.4730],
    "Slovakia": [48.6690, 19.6990],
    "Poland": [51.9194, 19.1451],
    "Netherlands": [52.1326, 5.2913],
    "Belgium": [50.5039, 4.4699],
    "Switzerland": [46.8182, 8.2275],
    "Portugal": [39.3999, -8.2245],
    "Denmark": [56.2639, 9.5018],
    "Sweden": [60.1282, 18.6435],
    "Finland": [61.9241, 25.7482],
    "Ireland": [53.4129, -8.2439],
    "New Zealand": [-40.9006, 174.8860],
    "Yemen": [15.5527, 48.5164],
    "Oman": [21.5126, 55.9233],
    "Syria": [34.8021, 38.9968],
    "Lebanon": [33.8547, 35.8623],
    "Jordan": [30.5852, 36.2384],
    "Kuwait": [29.3117, 47.4818],
    "Haiti": [18.9712, -72.2852],
    "Dominican Republic": [18.7357, -70.1627],
    "El Salvador": [13.7942, -88.8965],
    "Guatemala": [15.7835, -90.2308],
    "Honduras": [15.2000, -86.2419],
    "Nicaragua": [12.8654, -85.2072],
    "Costa Rica": [9.7489, -83.7534],
    "Panama": [8.5380, -80.7821],
    "Morocco": [31.7917, -7.0926],
    "Tunisia": [33.8869, 9.5375],
    "Chad": [15.4542, 18.7322],
    "Ghana": [7.9465, -1.0232],
    "Nigeria": [9.0820, 8.6753],
    "Eritrea": [15.1794, 39.7823],
    "Armenia": [40.0691, 45.0382],
    "Georgia": [42.3154, 43.3569],
    "Uzbekistan": [41.3775, 64.5853],
    "Madagascar": [-18.7669, 46.8691],
    "Namibia": [-22.9576, 18.4904],
    "Angola": [-11.2027, 17.8739],
    "Laos": [19.8563, 102.4955],
    "Benin": [9.3077, 2.3158],
    "Siam": [15.8700, 100.9925],
    "Burma": [21.9162, 95.9560],
    "Ceylon": [7.8731, 80.7718],
    "Nepal": [28.3949, 84.1240],
    "Zimbabwe": [-19.0154, 29.1549],
    "Lesotho": [-29.6100, 28.2336],
    "Brunei": [4.5353, 114.7277],
    "Sri Lanka": [7.8731, 80.7718],
    "Ukraine": [48.3794, 31.1656],
    "Guinea": [9.9456, -9.6966],
    "Kenya": [-0.0236, 37.9062],
    "Uganda": [1.3733, 32.2903],
    "Tanzania": [-6.3690, 34.8888],
    "Congo": [-0.2280, 15.8277],
    "DR Congo": [-4.0383, 21.7587],
    "Democratic Republic of the Congo": [-4.0383, 21.7587],
    "Zambia": [-13.1339, 27.8493],
    "Mozambique": [-18.6657, 35.5296],
    "Malawi": [-13.2543, 34.3015],
    "Palestine": [31.9522, 35.2332],
    "Qatar": [25.3548, 51.1839],
}

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    louvain_path = os.path.join(base_dir, "country_communities.csv")
    gn_path = os.path.join(base_dir, "country_communities_gn.csv")
    edges_path = os.path.join(base_dir, "direct_conflict_edges.csv")
    raw_wars_path = os.path.join(base_dir, "cleaned_wars_history.csv")
    output_js_path = os.path.join(base_dir, "world_map_data.js")

    print("Loading datasets...")
    df_louvain = pd.read_csv(louvain_path)
    df_gn = pd.read_csv(gn_path)
    df_edges = pd.read_csv(edges_path)
    df_raw = pd.read_csv(raw_wars_path)

    # Calculate average battle location coordinates per country as fallback
    df_raw['Latitude'] = pd.to_numeric(df_raw['Latitude'], errors='coerce')
    df_raw['Longitude'] = pd.to_numeric(df_raw['Longitude'], errors='coerce')
    country_battle_coords = df_raw.dropna(subset=['Latitude', 'Longitude']).groupby('Country')[['Latitude', 'Longitude']].mean().to_dict(orient='index')

    # Convert GN data to lookup
    gn_lookup = df_gn.set_index('Country').to_dict(orient='index')

    nodes = []
    missing_coords = []

    print("Processing country nodes...")
    for idx, row in df_louvain.iterrows():
        country = row['Country']
        l_comm = int(row['Community_ID'])
        degree = int(row['Degree'])
        part_coeff = float(row['Participation_Coefficient'])
        betweenness = float(row['Betweenness_Centrality'])
        weighted_bet = float(row['Weighted_Betweenness'])
        is_bridge = bool(row['Is_Bridge'])

        # GN specific community attributes
        gn_comm = 1
        gn_is_bridge = False
        gn_part_coeff = 0.0
        if country in gn_lookup:
            gn_comm = int(gn_lookup[country]['Community_ID'])
            gn_is_bridge = bool(gn_lookup[country]['Is_Bridge'])
            gn_part_coeff = float(gn_lookup[country]['Participation_Coefficient'])

        # Coordinate resolution
        lat, lon = None, None
        if country in COUNTRY_CENTROIDS:
            lat, lon = COUNTRY_CENTROIDS[country]
        elif country in country_battle_coords:
            lat = country_battle_coords[country]['Latitude']
            lon = country_battle_coords[country]['Longitude']
            print(f" -> Found fallback coordinates from battles for: {country} ({lat:.4f}, {lon:.4f})")
        else:
            # Fallback search matching substrings
            matched = False
            for k in country_battle_coords:
                if k.lower() in country.lower() or country.lower() in k.lower():
                    lat = country_battle_coords[k]['Latitude']
                    lon = country_battle_coords[k]['Longitude']
                    print(f" -> Matched partial name '{k}' for coordinates of: {country} ({lat:.4f}, {lon:.4f})")
                    matched = True
                    break
            if not matched:
                missing_coords.append(country)
                lat, lon = 0.0, 0.0  # Safe default

        nodes.append({
            "id": country,
            "lat": lat,
            "lon": lon,
            "louvain_comm": l_comm,
            "gn_comm": gn_comm,
            "degree": degree,
            "participation_coeff": part_coeff,
            "gn_participation_coeff": gn_part_coeff,
            "betweenness_centrality": betweenness,
            "weighted_betweenness": weighted_bet,
            "is_bridge": is_bridge,
            "gn_is_bridge": gn_is_bridge
        })

    if missing_coords:
        print(f"\nWARNING: Could not find coordinates for {len(missing_coords)} countries: {', '.join(missing_coords)}")

    # Format Edges
    edges = []
    print("Processing conflict edges...")
    for idx, row in df_edges.iterrows():
        source = row['Source']
        target = row['Target']
        weight = int(row['Weight'])
        
        edges.append({
            "source": source,
            "target": target,
            "weight": weight
        })

    # Prepare summary data for sidebar (top hubs/bridges per community)
    louvain_communities_summary = {}
    gn_communities_summary = {}

    for c in sorted(df_louvain['Community_ID'].unique()):
        sub = df_louvain[df_louvain['Community_ID'] == c]
        # Top 3 hubs in community by Degree
        hubs = sub.sort_values(by='Degree', ascending=False)['Country'].head(3).tolist()
        # Top bridges in community
        bridges = sub[sub['Is_Bridge'] == True]['Country'].tolist()
        louvain_communities_summary[int(c)] = {
            "size": len(sub),
            "hubs": hubs,
            "bridges": bridges
        }

    for c in sorted(df_gn['Community_ID'].unique()):
        sub = df_gn[df_gn['Community_ID'] == c]
        hubs = sub.sort_values(by='Degree', ascending=False)['Country'].head(3).tolist()
        bridges = sub[sub['Is_Bridge'] == True]['Country'].tolist()
        gn_communities_summary[int(c)] = {
            "size": len(sub),
            "hubs": hubs,
            "bridges": bridges
        }

    # Consolidated data
    world_map_data = {
        "nodes": nodes,
        "edges": edges,
        "louvain_summary": louvain_communities_summary,
        "gn_summary": gn_communities_summary
    }

    # Write as JS file
    with open(output_js_path, "w", encoding="utf-8") as f:
        f.write("// Auto-generated data for Geopolitical Conflict World Map Visualization\n")
        f.write("window.worldMapData = ")
        json.dump(world_map_data, f, indent=2)
        f.write(";\n")
        
    print(f"\nData written successfully to: {output_js_path}")
    print(f"Processed {len(nodes)} nodes and {len(edges)} edges.")

if __name__ == '__main__':
    main()
