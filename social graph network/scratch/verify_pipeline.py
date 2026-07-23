import pandas as pd
import os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cleaned_csv = os.path.join(base_dir, "cleaned_wars.csv")
normalized_csv = os.path.join(base_dir, "normalized_wars.csv")
edge_csv = os.path.join(base_dir, "direct_conflict_edges.csv")

# 1. Load data
df_clean = pd.read_csv(cleaned_csv)
df_norm = pd.read_csv(normalized_csv)
df_edges = pd.read_csv(edge_csv)

print("--- VERIFICATION REPORT ---")
print(f"cleaned_wars.csv rows: {len(df_clean)}")
print(f"normalized_wars.csv rows: {len(df_norm)}")
print(f"direct_conflict_edges.csv rows: {len(df_edges)}")

# 2. Check years are within the 300 year window (since 1726)
assert df_clean['Parsed_Year'].min() >= 1726, "Cleaned wars contain years before 1726!"
assert df_norm['Parsed_Year'].min() >= 1726, "Normalized wars contain years before 1726!"
print("[PASS] Time filtering: All wars are within the last 300 years (since 1726).")

# 3. Check that normalized_wars only contains modern countries (no Prussia, USSR, Ottoman Empire, etc.)
historical_terms = ["prussia", "ussr", "yugoslavia", "czechoslovakia", "ottoman", "persia", "sardinia", "byzantium", "rome"]
invalid_countries_detected = set()

for col in ['Side_A_Normalized', 'Side_B_Normalized']:
    for val in df_norm[col].dropna():
        for country in val.split(','):
            c_lower = country.strip().lower()
            if any(h in c_lower for h in historical_terms):
                invalid_countries_detected.add(country)

assert not invalid_countries_detected, f"Historical/invalid entities found in normalized_wars.csv: {invalid_countries_detected}"
print("[PASS] Sovereign-State Normalization: No historical entities found in normalized_wars.csv.")

# 4. Check edges mapping
edge_countries = set(df_edges['Source']) | set(df_edges['Target'])
invalid_edge_countries = set()
for c in edge_countries:
    c_lower = c.strip().lower()
    if any(h in c_lower for h in historical_terms):
        invalid_edge_countries.add(c)

assert not invalid_edge_countries, f"Historical/invalid entities found in direct_conflict_edges.csv: {invalid_edge_countries}"
print("[PASS] Graph Edges: No historical entities found in direct_conflict_edges.csv.")

# 5. Check weights (conflict counts)
multiple_conflict_pairs = df_edges[df_edges['Weight'] > 1]
print(f"Found {len(multiple_conflict_pairs)} country pairs with multiple conflicts.")
print("Top 5 most frequent conflicts:")
print(df_edges.sort_values(by='Weight', ascending=False).head(5))

print("====================================")
print("ALL AUTOMATED VERIFICATION CHECKS PASSED!")
print("====================================")
