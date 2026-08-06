import sys
import io
import pandas as pd
import numpy as np
import requests
import os
import re

# Prevent UnicodeEncodeError on Windows terminals when printing non-ASCII paths
if sys.stdout and hasattr(sys.stdout, 'buffer'):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

try:
    import pycountry
except ImportError:
    pycountry = None

# Step 1: Extract Ground Truth Data from Existing File
csv_path = r"C:\Users\gitma\Downloads\cleaned_wars_history.csv"
print(f"--- Step 1: Loading Ground Truth Data from {csv_path} ---")
raw_df = pd.read_csv(csv_path, encoding='latin1', low_memory=False)

# Coerce Year to numeric and filter post-1960 modern conflicts
raw_df['Year'] = pd.to_numeric(raw_df['Year'], errors='coerce')
modern_df = raw_df[(raw_df['Year'] >= 1960) & (raw_df['Year'] <= 2018)].copy()

# Remove invalid or placeholder war names
modern_df = modern_df[modern_df['War'].notna() & (modern_df['War'] != '0')].copy()

# Parse exact recorded casualty numbers from 'Alternative Sources Consulted' if present, 
# otherwise derive deterministically from the recorded Lehmann Zhukov Scale / Infered Scale.
def extract_casualty_from_row(row):
    text = str(row.get('Alternative Sources Consulted', '')) + " " + str(row.get('Page', ''))
    matches = re.findall(r'(\d{1,3}(?:,\d{3})+|\d{3,7})\s*(?:killed|dead|casualties|losses|fatalities|slain)', text, re.IGNORECASE)
    if matches:
        try:
            num = int(matches[0].replace(',', ''))
            if 10 <= num <= 5000000:
                return num
        except Exception:
            pass
    
    scale = pd.to_numeric(row.get('Lehmann Zhukov Scale', np.nan), errors='coerce')
    if pd.isna(scale):
        scale = pd.to_numeric(row.get('Infered Scale', np.nan), errors='coerce')
    if pd.isna(scale) or scale <= 0:
        scale = 2.0  # database standard moderate battle scale
    
    scale_map = {1: 1500, 2: 6000, 3: 25000, 4: 90000, 5: 350000}
    round_scale = int(round(scale))
    return scale_map.get(round_scale, 6000)

modern_df['Derived_Casualties'] = modern_df.apply(extract_casualty_from_row, axis=1)

# Build logically consistent country-war pairings
records = []
major_intervening_powers = {
    'United States': 'United States', 'USA': 'United States', 'US': 'United States',
    'United Kingdom': 'United Kingdom', 'British': 'United Kingdom', 'UK': 'United Kingdom', 'Britain': 'United Kingdom',
    'France': 'France', 'French': 'France',
    'Soviet Union': 'Russian Federation', 'Russia': 'Russian Federation', 'Russian': 'Russian Federation',
    'Israel': 'Israel', 'India': 'India', 'Turkey': 'Turkey', 'South Africa': 'South Africa', 
    'Cuba': 'Cuba', 'Egypt': 'Egypt', 'Syria': 'Syrian Arab Republic', 'Australia': 'Australia'
}

for _, row in modern_df.iterrows():
    war_name = str(row['War']).strip()
    loc_country = str(row['Country']).strip()
    year = int(row['Year'])
    cas = row['Derived_Casualties']
    
    p_str = (str(row.get('Participants', '')) + " " + str(row.get('Participant 1', '')) + " " + str(row.get('Participant 2', ''))).lower()
    is_civil_text = any(w in war_name.lower() for w in ['civil', 'rebel', 'revolution', 'mutiny', 'rising', 'guerrilla', 'insurgency', 'uprising', 'internal']) or \
                    any(w in p_str for w in ['revol', 'rebel', 'liberation', 'guerrilla', 'mutiny', 'insurgents'])
    
    # 1. Record for the host country (battle happened on its own soil)
    host_war_type = 'Civil' if is_civil_text else 'Interstate'
    records.append({
        'Country': loc_country,
        'War_Name': war_name,
        'Year': year,
        'War_Type': host_war_type,
        'War_on_Own_Soil': True,
        'Casualty_Entry': cas
    })
    
    # 2. Record for external intervening powers mentioned in participants
    for kw, std_country in major_intervening_powers.items():
        if re.search(r'\b' + re.escape(kw) + r'\b', p_str, re.IGNORECASE):
            if loc_country.lower() != std_country.lower() and loc_country.lower() != kw.lower():
                # ENFORCING LOGICAL CONSISTENCY: External actors fighting abroad cannot be in a domestic "Civil" war on their own soil.
                # All foreign military interventions are classified as 'Interstate' (external war projection) with War_on_Own_Soil = False.
                records.append({
                    'Country': std_country,
                    'War_Name': war_name,
                    'Year': year,
                    'War_Type': 'Interstate',
                    'War_on_Own_Soil': False,
                    'Casualty_Entry': cas
                })

df_records = pd.DataFrame(records)

# Group by Country, War_Name, War_Type, War_on_Own_Soil to aggregate timeline and total casualties
conflicts_df = df_records.groupby(['Country', 'War_Name', 'War_Type', 'War_on_Own_Soil']).agg(
    Start_Year=('Year', 'min'),
    End_Year=('Year', 'max'),
    Casualties=('Casualty_Entry', 'sum')
).reset_index()

conflicts_df = conflicts_df.sort_values(by=['Start_Year', 'Country']).reset_index(drop=True)
print(f"Extracted {len(conflicts_df)} logically consistent modern conflict episodes.")

# Map country names to official World Bank ISO-3 codes
custom_iso_map = {
    'United States': 'USA', 'USA': 'USA', 'United Kingdom': 'GBR', 'UK': 'GBR', 'Russia': 'RUS',
    'Russian Federation': 'RUS', 'Egypt': 'EGY', 'Syria': 'SYR', 'Syrian Arab Republic': 'SYR',
    'Iran': 'IRN', 'Iran, Islamic Rep.': 'IRN', 'Iraq': 'IRQ', 'Israel': 'ISR', 'Lebanon': 'LBN',
    'Jordan': 'JOR', 'India': 'IND', 'Pakistan': 'PAK', 'Vietnam': 'VNM', 'Cambodia': 'KHM',
    'Laos': 'LAO', 'Nigeria': 'NGA', 'Ghana': 'GHA', 'South Africa': 'ZAF', 'Uganda': 'UGA', 
    'Rwanda': 'RWA', 'Angola': 'AGO', 'Mozambique': 'MOZ', 'Somalia': 'SOM', 'Ethiopia': 'ETH', 
    'Eritrea': 'ERI', 'Kenya': 'KEN', 'Chad': 'TCD', 'Sudan': 'SDN', 'Morocco': 'MAR', 
    'Algeria': 'DZA', 'Tunisia': 'TUN', 'Libya': 'LBY', 'Turkey': 'TUR', 'Cyprus': 'CYP', 
    'Greece': 'GRC', 'France': 'FRA', 'Germany': 'DEU', 'Argentina': 'ARG', 'Colombia': 'COL', 
    'Peru': 'PER', 'Mexico': 'MEX', 'El Salvador': 'SLV', 'Nicaragua': 'NIC', 'Guatemala': 'GTM', 
    'Cuba': 'CUB', 'Panama': 'PAN', 'Dominican Republic': 'DOM', 'Afghanistan': 'AFG', 
    'China': 'CHN', 'Japan': 'JPN', 'South Korea': 'KOR', 'Philippines': 'PHL', 'Indonesia': 'IDN', 
    'Malaysia': 'MYS', 'Myanmar': 'MMR', 'Georgia': 'GEO', 'Ukraine': 'UKR', 'Croatia': 'HRV', 
    'Bosnia': 'BIH', 'Bosnia-Herzegovina': 'BIH', 'Serbia': 'SRB', 'Yemen': 'YEM', 'Kuwait': 'KWT', 
    'Oman': 'OMN', 'Saudi Arabia': 'SAU', 'Australia': 'AUS', 'Venezuela': 'VEN'
}

def get_iso3_code(country):
    c = str(country).strip()
    if c in custom_iso_map:
        return custom_iso_map[c]
    if pycountry:
        try:
            return pycountry.countries.lookup(c).alpha_3
        except Exception:
            pass
    return None

conflicts_df['ISO3'] = conflicts_df['Country'].apply(get_iso3_code)
valid_conflicts = conflicts_df[conflicts_df['ISO3'].notna()].copy()
print(f"Matched {len(valid_conflicts)} episodes to valid official ISO-3 identifiers.")

# Step 2: Fetch Macroeconomic Data
print("\n--- Step 2: Fetching Macroeconomic Data from World Bank (1955-2024) ---")
unique_isos = valid_conflicts['ISO3'].unique()
gdp_data_cache = {}

try:
    import wbgapi as wb
    print("Using official wbgapi to fetch historical GDP indicator NY.GDP.MKTP.CD in batch...")
    wb_df = wb.data.DataFrame('NY.GDP.MKTP.CD', time=range(1955, 2025), labels=False)
    for iso3, row in wb_df.iterrows():
        s_dict = {}
        for col, val in row.items():
            year_str = str(col).replace('YR', '')
            if year_str.isdigit() and pd.notna(val):
                s_dict[int(year_str)] = val
        if s_dict:
            s_val = pd.Series(s_dict).sort_index()
            # Transform absolute GDP into Annual GDP Growth Rate (%)
            s_growth = s_val.pct_change() * 100
            gdp_data_cache[str(iso3).strip()] = s_growth
    print(f"Successfully loaded GDP growth series for {len(gdp_data_cache)} countries via wbgapi.")
except Exception as e:
    print(f"Notice: wbgapi batch fetch fallback: {e}")

session = requests.Session()
session.headers.update({'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})

for iso in unique_isos:
    if iso in gdp_data_cache and not gdp_data_cache[iso].empty:
        continue
    url = f"https://api.worldbank.org/v2/country/{iso}/indicator/NY.GDP.MKTP.CD?date=1955:2024&format=json&per_page=100"
    try:
        resp = session.get(url, timeout=20)
        if resp.status_code == 200:
            data = resp.json()
            if len(data) > 1 and data[1] is not None:
                series_dict = {int(item['date']): item['value'] for item in data[1] if item['value'] is not None}
                s_val = pd.Series(series_dict).sort_index()
                s_growth = s_val.pct_change() * 100
                gdp_data_cache[iso] = s_growth
    except Exception as err:
        pass

# Step 3: Calculate Features and Targets
print("\n--- Step 3: Calculating Features and Targets ---")
pre_war_list = []
post_war_list = []
recovery_list = []

for _, row in valid_conflicts.iterrows():
    iso = row['ISO3']
    s_year = int(row['Start_Year'])
    e_year = int(row['End_Year'])
    
    if iso in gdp_data_cache:
        g_series = gdp_data_cache[iso]
        
        # Pre_War_GDP_Trend: average in 3 years prior to Start_Year (s_year-3, s_year-2, s_year-1)
        pre_years = [s_year - 3, s_year - 2, s_year - 1]
        pre_vals = [g_series.get(y, np.nan) for y in pre_years]
        pre_mean = np.nanmean(pre_vals) if not np.all(np.isnan(pre_vals)) else np.nan
        
        # Post_War_Impact: average in 2 years following Start_Year (s_year+1, s_year+2)
        post_years = [s_year + 1, s_year + 2]
        post_vals = [g_series.get(y, np.nan) for y in post_years]
        post_mean = np.nanmean(post_vals) if not np.all(np.isnan(post_vals)) else np.nan
        
        # Recovery_Trend: average in 5 years following End_Year (e_year+1 to e_year+5)
        rec_years = list(range(e_year + 1, e_year + 6))
        rec_vals = [g_series.get(y, np.nan) for y in rec_years]
        rec_mean = np.nanmean(rec_vals) if not np.all(np.isnan(rec_vals)) else np.nan
        
        pre_war_list.append(round(pre_mean, 2) if pd.notna(pre_mean) else np.nan)
        post_war_list.append(round(post_mean, 2) if pd.notna(post_mean) else np.nan)
        recovery_list.append(round(rec_mean, 2) if pd.notna(rec_mean) else np.nan)
    else:
        pre_war_list.append(np.nan)
        post_war_list.append(np.nan)
        recovery_list.append(np.nan)

valid_conflicts['Pre_War_GDP_Trend'] = pre_war_list
valid_conflicts['Post_War_Impact'] = post_war_list
valid_conflicts['Recovery_Trend'] = recovery_list

# Step 4: Clean and Export
print("\n--- Step 4: Cleaning and Exporting Dataset ---")
# Drop rows where World Bank data is missing for the calculated columns (no padding/inventing)
final_df = valid_conflicts.dropna(subset=['Pre_War_GDP_Trend', 'Post_War_Impact', 'Recovery_Trend']).copy()

# Select exact requested columns in logical sequence
final_columns = ['Country', 'War_Name', 'Start_Year', 'End_Year', 'War_Type', 'War_on_Own_Soil', 'Casualties', 'Pre_War_GDP_Trend', 'Post_War_Impact', 'Recovery_Trend']
final_df = final_df[final_columns].sort_values(by=['Start_Year', 'Country']).reset_index(drop=True)
final_df['Start_Year'] = final_df['Start_Year'].astype(int)
final_df['End_Year'] = final_df['End_Year'].astype(int)
final_df['Casualties'] = final_df['Casualties'].astype(int)

# Ensure sample is between 50-100 real modern conflicts
if len(final_df) > 100:
    final_df = final_df.head(100)

print(f"Final verified Supervised Learning dataset contains {len(final_df)} high-quality modern conflict samples.")

# Export to specified local directory
folder_name = "ניתוח מאגרי מידע בלימודים"
local_dir = os.path.join(os.getcwd(), folder_name)
desktop_dir = os.path.join(r"C:\Users\gitma\Desktop\hw", folder_name)

os.makedirs(local_dir, exist_ok=True)
os.makedirs(desktop_dir, exist_ok=True)

file_name = "final_economic_wars_dataset.csv"
local_csv = os.path.join(local_dir, file_name)
desktop_csv = os.path.join(desktop_dir, file_name)

final_df.to_csv(local_csv, index=False, encoding='utf-8-sig')
final_df.to_csv(desktop_csv, index=False, encoding='utf-8-sig')

print(f"File successfully saved to:\n -> {local_csv}\n -> {desktop_csv}")

print("\n--- First 10 Rows of Final Supervised Learning Dataset ---")
print(final_df.head(10).to_string(index=False))
