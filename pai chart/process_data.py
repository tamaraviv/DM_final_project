import pandas as pd
import numpy as np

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
        # Check if negative number
        if len(parts) == 2 and parts[0] == '':
            return -int(parts[1])
        else:
            return int(parts[0])
    return int(y_str)

df['ParsedYear'] = df['Year'].apply(parse_year)

# Continent mapping dictionary for unique clean countries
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
    lon = row['Longitude']
    
    if country in country_to_continent:
        # Transcontinental adjustments
        if country == 'russia':
            if pd.notna(lon) and lon > 60:
                return 'Asia'
            else:
                return 'Europe'
        elif country == 'turkey':
            if pd.notna(lon) and lon < 26.4:
                return 'Europe'
            else:
                return 'Asia'
        elif country == 'egypt':
            if pd.notna(lon) and lon > 32.5:
                return 'Asia'
            else:
                return 'Africa'
        elif country == 'kazakhstan':
            if pd.notna(lon) and lon < 50:
                return 'Europe'
            else:
                return 'Asia'
        return country_to_continent[country]
        
    # If no country name, use coordinates
    if pd.notna(lat) and pd.notna(lon):
        if -35 <= lat <= 37 and -17 <= lon <= 51:
            return 'Africa'
        elif 35 <= lat <= 85 and -25 <= lon <= 60:
            return 'Europe'
        elif 5 <= lat <= 75 and 26 <= lon <= 180:
            return 'Asia'
        elif 7 <= lat <= 85 and -170 <= lon <= -30:
            return 'North America'
        elif -60 <= lat <= 15 and -90 <= lon <= -30:
            return 'South America'
        elif -50 <= lat <= 0 and 110 <= lon <= 180:
            return 'Oceania'
            
    return 'Other/Unknown'

df['Continent'] = df.apply(get_continent, axis=1)

# Group into periods
# Period 1: 1300–1699
# Period 2: 1700–2099
period1 = df[(df['ParsedYear'] >= 1300) & (df['ParsedYear'] <= 1699)]
period2 = df[(df['ParsedYear'] >= 1700) & (df['ParsedYear'] <= 2099)]

print("Period 1 total wars:", len(period1))
print(period1['Continent'].value_counts())
print("\nPeriod 2 total wars:", len(period2))
print(period2['Continent'].value_counts())
