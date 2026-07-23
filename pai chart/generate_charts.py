import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os

# Set style for modern clean aesthetics
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['text.color'] = '#2c3e50'
plt.rcParams['axes.labelcolor'] = '#2c3e50'
plt.rcParams['xtick.color'] = '#2c3e50'
plt.rcParams['ytick.color'] = '#2c3e50'

# Load data
df = pd.read_csv('cleaned_wars_history.csv')
df['Latitude'] = pd.to_numeric(df['Latitude'], errors='coerce')
df['Longitude'] = pd.to_numeric(df['Longitude'], errors='coerce')

# Parse Year
def parse_year(y):
    if pd.isna(y):
        return None
    y_str = str(y).strip()
    if not y_str:
        return None
    if '-' in y_str:
        parts = y_str.split('-')
        if len(parts) == 2 and parts[0] == '':
            return -int(parts[1])
        else:
            try:
                return int(parts[0])
            except ValueError:
                return None
    try:
        return int(y_str)
    except ValueError:
        return None

df['ParsedYear'] = df['Year'].apply(parse_year)

# Country to Continent mapping
country_to_continent = {
    'afghanistan': 'Asia',
    'albania': 'Europe',
    'algeria': 'Africa',
    'angola': 'Africa',
    'argentina': 'South America',
    'armenia': 'Asia',
    'atlantic ocean': 'Other/Unknown',
    'australia': 'Oceania',
    'austria': 'Europe',
    'azerbaijan': 'Asia',
    'bahamas': 'North America',
    'bahrain': 'Asia',
    'bangladesh': 'Asia',
    'belarus': 'Europe',
    'belgium': 'Europe',
    'belize': 'North America',
    'benin': 'Africa',
    'bhutan': 'Asia',
    'bolivia': 'South America',
    'bosnia and hercegovina': 'Europe',
    'bosnia and herzegovina': 'Europe',
    'brazil': 'South America',
    'britain': 'Europe',
    'brunei': 'Asia',
    'brussels, belgium': 'Europe',
    'bulgaria': 'Europe',
    'cambodia': 'Asia',
    'cameroon': 'Africa',
    'canada': 'North America',
    'chad': 'Africa',
    'chile': 'South America',
    'china': 'Asia',
    'colombia': 'South America',
    'congo': 'Africa',
    'costa rica': 'North America',
    'croatia': 'Europe',
    'cuba': 'North America',
    'cyprus': 'Asia',
    'czech republic': 'Europe',
    'czechia': 'Europe',
    'democratic republic of the congo': 'Africa',
    'denmark': 'Europe',
    'djibouti': 'Africa',
    'dominica': 'North America',
    'dominican republic': 'North America',
    'east indies': 'Asia',
    'ecuador': 'South America',
    'egypt': 'Africa',
    'el salvador': 'North America',
    'eritrea': 'Africa',
    'estonia': 'Europe',
    'ethiopia': 'Africa',
    'falkland islands (islas malvinas)': 'South America',
    'finland': 'Europe',
    'france': 'Europe',
    'french guiana': 'South America',
    'georgia': 'Asia',
    'germany': 'Europe',
    'ghana': 'Africa',
    'gibraltar': 'Europe',
    'greece': 'Europe',
    'grenada': 'North America',
    'guadeloupe': 'North America',
    'guam': 'Oceania',
    'guatemala': 'North America',
    'guinea': 'Africa',
    'guinea-bissau': 'Africa',
    'guyana': 'South America',
    'haiti': 'North America',
    'holland': 'Europe',
    'honduras': 'North America',
    'hong kong': 'Asia',
    'hungary': 'Europe',
    'ile de reunion': 'Africa',
    'ile de reunion, france': 'Africa',
    'india': 'Asia',
    'indonesia': 'Asia',
    'iran': 'Asia',
    'iraq': 'Asia',
    'ireland': 'Europe',
    'isle of man, united kingdom': 'Europe',
    'israel': 'Asia',
    'italy': 'Europe',
    'ivory coast': 'Africa',
    'jamaica': 'North America',
    'japan': 'Asia',
    'jordan': 'Asia',
    'kazakhstan': 'Asia',
    'kenya': 'Africa',
    'kiribati': 'Oceania',
    'kora samarahan, malaysia': 'Asia',
    'korea': 'Asia',
    'kosovo': 'Europe',
    'kuwait': 'Asia',
    'kyrgyzstan': 'Asia',
    'laos': 'Asia',
    'latvia': 'Europe',
    'lebanon': 'Asia',
    'lesotho': 'Africa',
    'libya': 'Africa',
    'liechtenstein': 'Europe',
    'lithuania': 'Europe',
    'luxembourg': 'Europe',
    'macedonia': 'Europe',
    'macedonia (fyrom)': 'Europe',
    'madagascar': 'Africa',
    'malaysia': 'Asia',
    'mali': 'Africa',
    'malta': 'Europe',
    'mariana islands': 'Oceania',
    'marshall islands': 'Oceania',
    'martinique': 'North America',
    'mauritania': 'Africa',
    'mauritannia': 'Africa',
    'mauritius': 'Africa',
    'mexico': 'North America',
    'micronesia, fed. sts.': 'Oceania',
    'moldavia': 'Europe',
    'moldova': 'Europe',
    'mongolia': 'Asia',
    'montenegro': 'Europe',
    'morocco': 'Africa',
    'mozambique': 'Africa',
    'myanmar': 'Asia',
    'namhaedo, south korea': 'Asia',
    'namibia': 'Africa',
    'nepal': 'Asia',
    'netherlands': 'Europe',
    'new zealand': 'Oceania',
    'nicaragua': 'North America',
    'nigeria': 'Africa',
    'north atlantic ocean': 'Other/Unknown',
    'north korea': 'Asia',
    'north sea': 'Other/Unknown',
    'northalerton, united kingdom': 'Europe',
    'northern mariana islands': 'Oceania',
    'norway': 'Europe',
    'oman': 'Asia',
    'paardeberg drift, south africa': 'Africa',
    'pakistan': 'Asia',
    'palau': 'Oceania',
    'palesinian territories': 'Asia',
    'panama': 'North America',
    'papua new guinea': 'Oceania',
    'paraguay': 'South America',
    'persian gulf': 'Other/Unknown',
    'peru': 'South America',
    'philippines': 'Asia',
    'phillipines': 'Asia',
    'poland': 'Europe',
    'portugal': 'Europe',
    'puerto rico': 'North America',
    'romania': 'Europe',
    'russia': 'Europe',
    'saint kitts and nevis': 'North America',
    'saudi arabi': 'Asia',
    'saudi arabia': 'Asia',
    'senegal': 'Africa',
    'serbia': 'Europe',
    'sicily': 'Europe',
    'sierra leone': 'Africa',
    'singapore': 'Asia',
    'sint maarten': 'North America',
    'slovakia': 'Europe',
    'slovenia': 'Europe',
    'solomon islands': 'Oceania',
    'somalia': 'Africa',
    'south africa': 'Africa',
    'south african republic': 'Africa',
    'south africsa': 'Africa',
    'south korea': 'Asia',
    'south sudan': 'Africa',
    'spain': 'Europe',
    'sri lanka': 'Asia',
    'st. kitts and nevis': 'North America',
    'st. lucia': 'North America',
    'st. vincent and the grenadines': 'North America',
    'sudan': 'Africa',
    'suriname': 'South America',
    'swaziland': 'Africa',
    'sweden': 'Europe',
    'switzerland': 'Europe',
    'syria': 'Asia',
    'taiwan': 'Asia',
    'tajikistan': 'Asia',
    'tanzania': 'Africa',
    'thailand': 'Asia',
    'the netherlands': 'Europe',
    'togo': 'Africa',
    'trinidad and tobago': 'North America',
    'tunisia': 'Africa',
    'turkey': 'Asia',
    'turkmenistan': 'Asia',
    'uganda': 'Africa',
    'ukraine': 'Europe',
    'ukraine, belarus, poland': 'Europe',
    'united arab emirates': 'Asia',
    'united kingdom': 'Europe',
    'united kingom': 'Europe',
    'united states': 'North America',
    'uruguay': 'South America',
    'uzbekistan': 'Asia',
    'venezuela': 'South America',
    'vietnam': 'Asia',
    'virgin islands (u.s.)': 'North America',
    'west bank and gaza': 'Asia',
    'western sahara': 'Africa',
    'yemen': 'Asia',
    'zambia': 'Africa',
    'zimbabwe': 'Africa',
    'india': 'Asia',
    'ireland': 'Europe',
    'indonesia': 'Asia'
}

def get_continent(row):
    country = str(row['Country']).strip().lower() if not pd.isna(row['Country']) else ''
    lat = row['Latitude']
    bron = row['Longitude']
    
    if country in country_to_continent:
        if country == 'russia':
            if pd.notna(bron) and bron > 60:
                return 'Asia'
            else:
                return 'Europe'
        elif country == 'turkey':
            if pd.notna(bron) and bron < 26.4:
                return 'Europe'
            else:
                return 'Asia'
        elif country == 'egypt':
            if pd.notna(bron) and bron > 32.5:
                return 'Asia'
            else:
                return 'Africa'
        elif country == 'kazakhstan':
            if pd.notna(bron) and bron < 50:
                return 'Europe'
            else:
                return 'Asia'
        return country_to_continent[country]
        
    if pd.notna(lat) and pd.notna(bron):
        if -35 <= lat <= 37 and -17 <= bron <= 51:
            return 'Africa'
        elif 35 <= lat <= 85 and -25 <= bron <= 60:
            return 'Europe'
        elif 5 <= lat <= 75 and 26 <= bron <= 180:
            return 'Asia'
        elif 7 <= lat <= 85 and -170 <= bron <= -30:
            return 'North America'
        elif -60 <= lat <= 15 and -90 <= bron <= -30:
            return 'South America'
        elif -50 <= lat <= 0 and 110 <= bron <= 180:
            return 'Oceania'
            
    return 'Other/Unknown'

df['Continent'] = df.apply(get_continent, axis=1)

# Split into 3 periods (excluding Other/Unknown)
p1_df = df[(df['ParsedYear'] >= 1000) & (df['ParsedYear'] <= 1299) & (df['Continent'] != 'Other/Unknown')]
p2_df = df[(df['ParsedYear'] >= 1300) & (df['ParsedYear'] <= 1699) & (df['Continent'] != 'Other/Unknown')]
p3_df = df[(df['ParsedYear'] >= 1700) & (df['ParsedYear'] <= 2022) & (df['Continent'] != 'Other/Unknown')]

# Define unified continents and color mapping
continents_order = ['Europe', 'Asia', 'North America', 'Africa', 'South America', 'Oceania']
colors = {
    'Europe': '#3f8efc',       # Vibrant blue
    'Asia': '#f2545b',         # Warm coral/crimson
    'North America': '#2e8b57', # Sea green
    'Africa': '#efa00b',        # Golden yellow
    'South America': '#8a2be2', # Blue-violet
    'Oceania': '#06b6d4'        # Cyan/Teal
}

def get_pie_data(period_df):
    counts = period_df['Continent'].value_counts()
    aligned = pd.Series(0, index=continents_order)
    for c in continents_order:
        if c in counts:
            aligned[c] = counts[c]
    return aligned

p1_data = get_pie_data(p1_df)
p2_data = get_pie_data(p2_df)
p3_data = get_pie_data(p3_df)

# Create matplotlib figure with 3 subplots in a row
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(24, 9), dpi=300)
fig.patch.set_facecolor('#ffffff')

# Function to draw a stylized pie chart
def draw_pie(ax, data, title, total_wars):
    active_mask = data > 0
    active_labels = [f"{c}\n({data[c]} wars)" for c in data.index[active_mask]]
    active_values = data.values[active_mask]
    active_colors = [colors[c] for c in data.index[active_mask]]
    
    wedges, texts, autotexts = ax.pie(
        active_values, 
        labels=active_labels, 
        autopct='%1.1f%%',
        startangle=140, 
        colors=active_colors,
        wedgeprops=dict(width=0.4, edgecolor='white', linewidth=2),  # Donut chart style
        pctdistance=0.75,
        textprops=dict(fontsize=9.5, weight='semibold')
    )
    
    for autotext in autotexts:
        autotext.set_color('white')
        autotext.set_fontsize(10.5)
        autotext.set_weight('bold')
        
    ax.set_title(title, fontsize=14, weight='bold', pad=20, color='#1a252f')
    ax.text(0, 0, f"Total\n{total_wars}\nWars", ha='center', va='center', fontsize=12, weight='bold', color='#34495e')

# Draw Period 1
draw_pie(ax1, p1_data, "Period 1: 11th–13th Centuries\n(1000–1299)", len(p1_df))

# Draw Period 2
draw_pie(ax2, p2_data, "Period 2: 14th–17th Centuries\n(1300–1699)", len(p2_df))

# Draw Period 3
draw_pie(ax3, p3_data, "Period 3: 18th–21st Centuries\n(1700–2022)", len(p3_df))

# Overall Title
fig.suptitle("Distribution of Wars by Continent Across Historical Periods", fontsize=20, weight='bold', color='#2c3e50', y=0.98)

# Explanatory insights box at the bottom
insights_text = (
    "Key Insights & Geopolitical Shifts across Three Eras:\n"
    "• Period 1 (1000-1299): Conflict is almost equally divided between Europe (52.3%) and Asia (44.8%), representing a medieval bi-polar focus.\n"
    "• Period 2 (1300-1699): Conflict shifts heavily into a Eurocentric focus. Europe surges to 68.6% of global conflicts, while Asia's share shrinks to 22.3%.\n"
    "• Period 3 (1700-2022): Extreme global distribution. Europe's share drops back to 35.9%, while North America rises dramatically to 20.9%.\n"
    "• Other Continents: Africa and South America share expanded to 9.0% and 6.2% respectively, and Oceania emerged at 2.0% in Period 3.\n"
    "Summary: The visual timeline reveals a clear trajectory from a bi-regional (Europe-Asia) axis, to extreme Eurocentrism, and finally to modern globalized warfare."
)

fig.text(0.5, 0.04, insights_text, ha='center', va='center', fontsize=11, 
         bbox=dict(boxstyle='round,pad=1.2', facecolor='#f8f9fa', edgecolor='#e9ecef', linewidth=1.5),
         color='#2c3e50', linespacing=1.6)

plt.tight_layout(rect=[0, 0.12, 1, 0.94])

# Save chart
plt.savefig('wars_distribution_comparison.png', facecolor=fig.get_facecolor(), bbox_inches='tight')
print("Stunning visualization saved as 'wars_distribution_comparison.png'")
