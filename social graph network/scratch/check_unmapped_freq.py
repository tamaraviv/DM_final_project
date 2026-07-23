import pandas as pd
import re
from collections import Counter

df = pd.read_csv("cleaned_wars_history.csv")

def parse_year(year_val):
    if pd.isna(year_val):
        return None
    matches = re.findall(r'-?\d+', str(year_val))
    if not matches:
        return None
    return max([int(m) for m in matches])

df['parsed_year'] = df['Year'].apply(parse_year)
df_filtered = df[df['parsed_year'] >= 1726]

# Count frequencies
frequency = Counter()
for col in ['Participant 1', 'Participant 2', 'Winner', 'Loser']:
    for val in df_filtered[col].dropna():
        for part in re.split(r'[,;]', str(val)):
            p = part.strip().strip('"').strip("'").strip()
            if p:
                frequency[p] += 1

# Import mapping function
import sys
sys.path.append("scratch")
from test_mapping import normalize_to_sovereign

unmapped_freq = []
for p, count in frequency.items():
    if not normalize_to_sovereign(p):
        unmapped_freq.append((p, count))

unmapped_freq.sort(key=lambda x: x[1], reverse=True)

print("Top 100 most frequent unmapped participants:")
for name, count in unmapped_freq[:100]:
    print(f"  {name:<40} : {count}")
