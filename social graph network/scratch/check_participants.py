import pandas as pd
import re
import os

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
csv_path = os.path.join(base_dir, "cleaned_wars_history.csv")

df = pd.read_csv(csv_path)

def parse_year(year_val):
    if pd.isna(year_val):
        return None
    matches = re.findall(r'-?\d+', str(year_val))
    if not matches:
        return None
    return max([int(m) for m in matches])

df['parsed_year'] = df['Year'].apply(parse_year)
df_filtered = df[df['parsed_year'] >= 1726]

participants = set()
for col in ['Participant 1', 'Participant 2', 'Winner', 'Loser']:
    for val in df_filtered[col].dropna().unique():
        for part in re.split(r'[,;]', str(val)):
            p = part.strip().strip('"').strip("'").strip()
            if p:
                participants.add(p)

print('Number of unique participants in last 300 years:', len(participants))
sorted_parts = sorted(list(participants))
print('Sample of participants (first 150):')
for p in sorted_parts[:150]:
    print(f"  {p}")

# Let's also save all of them to a text file for inspection
with open(os.path.join(os.path.dirname(__file__), "all_participants.txt"), "w", encoding="utf-8") as f:
    for p in sorted_parts:
        f.write(p + "\n")
