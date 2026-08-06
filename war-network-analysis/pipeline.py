import pandas as pd
import numpy as np
import networkx as nx
import re
import os
from datetime import datetime
import matplotlib.pyplot as plt
from pyvis.network import Network

# 1. Exact mapping of historical entities to modern sovereign states
EXACT_MAP = {
    # Empires & Historical States
    "abyssinia": "Ethiopia",
    "algiers": "Algeria",
    "austria-hungary": ["Austria", "Hungary"],
    "austro-hungarian empire": ["Austria", "Hungary"],
    "austro-hungry": ["Austria", "Hungary"],
    "bavaria": "Germany",
    "prussia": "Germany",
    "saxony": "Germany",
    "baden": "Germany",
    "wurttemberg": "Germany",
    "hanover": "Germany",
    "hesse": "Germany",
    "brunswick": "Germany",
    "anhalt-dessau": "Germany",
    "german empire": "Germany",
    "weimar republic": "Germany",
    "third reich": "Germany",
    "west germany": "Germany",
    "east germany": "Germany",
    "holy roman empire": "Germany",
    
    # Italy
    "sardinia": "Italy",
    "kingdom of sardinia": "Italy",
    "piedmont": "Italy",
    "piedmont-sardinia": "Italy",
    "two sicilies": "Italy",
    "kingdom of the two sicilies": "Italy",
    "papal states": "Italy",
    "tuscany": "Italy",
    "parma": "Italy",
    "modena": "Italy",
    "venice": "Italy",
    "genoa": "Italy",
    "republic of venice": "Italy",
    "kingdom of italy": "Italy",
    "naples": "Italy",
    "sardinia-piedmont": "Italy",
    "savoy": "Italy",
    
    # UK / British
    "great britain": "United Kingdom",
    "england": "United Kingdom",
    "scotland": "United Kingdom",
    "wales": "United Kingdom",
    "british empire": "United Kingdom",
    "british east india company": "United Kingdom",
    "east india company": "United Kingdom",
    "royalists": "United Kingdom",
    "parliamentarians": "United Kingdom",
    "united kingdom": "United Kingdom",
    "untied kingdom": "United Kingdom",
    "united states": "United States",
    "usa": "United States",
    
    # Russia / USSR
    "ussr": "Russia",
    "soviet union": "Russia",
    "russian empire": "Russia",
    "bolsheviks": "Russia",
    "whites": "Russia",
    "red army": "Russia",
    
    # Turkey / Ottoman
    "ottoman empire": "Turkey",
    "ottomans": "Turkey",
    "sublime porte": "Turkey",
    
    # China
    "qing dynasty": "China",
    "ming dynasty": "China",
    "republic of china": "China",
    "chinese communists": "China",
    "chinese nationalists": "China",
    "kuomintang": "China",
    "taiping": "China",
    "manchuria": "China",
    "manchukuo": "China",
    "tibet": "China",
    
    # Iran / Persia
    "persia": "Iran",
    "persian empire": "Iran",
    
    # Successors
    "czechoslovakia": ["Czech Republic", "Slovakia"],
    "yugoslavia": ["Serbia", "Croatia", "Slovenia", "Bosnia and Herzegovina", "Montenegro", "North Macedonia", "Kosovo"],
    
    # Others
    "transvaal": "South Africa",
    "orange free state": "South Africa",
    "boers": "South Africa",
    "zulu kingdom": "South Africa",
    "siam": "Thailand",
    "burma": "Myanmar",
    "ceylon": "Sri Lanka",
    "new granada": "Colombia",
    "gran colombia": "Colombia",
    "wallachia": "Romania",
    "moldavia": "Romania",
    "marathas": "India",
    "mughal empire": "India",
    "sikh empire": "India",
    "mysore": "India",
    "hyderabad": "India",
    "bengal": "India",
    "oudh": "India",
    "nepal": "Nepal",
    "gorkha": "Nepal",
}

# Stem-based rules for containment matching
STEMS = [
    # US / America
    ("america", "United States"),
    ("u.s.", "United States"),
    ("usa", "United States"),
    ("u.s.a.", "United States"),
    ("united states", "United States"),
    ("confederate", "United States"),
    ("filibusters", "United States"),
    ("seminole", "United States"),
    ("cherokee", "United States"),
    ("apache", "United States"),
    ("arapaho", "United States"),
    ("sioux", "United States"),
    ("comanche", "United States"),
    ("commanche", "United States"),
    ("cheyenne", "United States"),
    ("navajo", "United States"),
    ("iroquois", "United States"),
    ("shoshone", "United States"),
    ("flathead", "United States"),
    ("kiowa", "United States"),
    ("klamath", "United States"),
    ("lakota", "United States"),
    ("modoc", "United States"),
    ("mohawk", "United States"),
    ("ojibwe", "United States"),
    ("osage", "United States"),
    ("pawnee", "United States"),
    ("paiute", "United States"),
    ("shawnee", "United States"),
    ("wampanoag", "United States"),
    ("bannock", "United States"),
    ("assiniboine", "United States"),
    ("blackfoot", "United States"),
    ("chippewa", "United States"),
    ("virginia", "United States"),
    ("texas", "United States"),
    ("texan", "United States"),
    ("abenaki", "United States"),
    ("chickasaw", "United States"),
    ("creek", "United States"),
    ("massachussetts", "United States"),
    ("new york", "United States"),
    ("new hampshire", "United States"),
    ("kamehameha", "United States"),
    ("kalanikupulu", "United States"),
    ("florida", "United States"),
    ("hawaii", "United States"),
    ("kickapoo", "United States"),
    ("whitman", "United States"),
    ("yakima", "United States"),
    ("klikitat", "United States"),
    ("chinook", "United States"),
    ("pueblos", "United States"),
    ("north carolina", "United States"),
    ("untied states", "United States"),
    
    # UK / British
    ("united kingdom", "United Kingdom"),
    ("untied kingdom", "United Kingdom"),
    ("british", "United Kingdom"),
    ("britain", "United Kingdom"),
    ("england", "United Kingdom"),
    ("english", "United Kingdom"),
    ("scotland", "United Kingdom"),
    ("scottish", "United Kingdom"),
    ("welsh", "United Kingdom"),
    ("jacobite", "United Kingdom"),
    
    # Russia
    ("russia", "Russia"),
    ("russsia", "Russia"),
    ("soviet", "Russia"),
    ("ussr", "Russia"),
    ("bolshevik", "Russia"),
    ("cossack", "Russia"),
    ("siberia", "Russia"),
    ("dagestan", "Russia"),
    ("murid", "Russia"),
    ("chechen", "Russia"),
    ("buryat", "Russia"),
    
    # Germany
    ("german", "Germany"),
    ("prussia", "Germany"),
    ("bavaria", "Germany"),
    ("saxony", "Germany"),
    ("hanover", "Germany"),
    ("hannover", "Germany"),
    ("hesse", "Germany"),
    ("third reich", "Germany"),
    ("weimar", "Germany"),
    ("saxe-coburg", "Germany"),
    ("wurt", "Germany"),
    ("mecklenburg", "Germany"),
    ("schleswig", "Germany"),
    ("holstein", "Germany"),
    
    # France
    ("france", "France"),
    ("french", "France"),
    ("vendeen", "France"),
    
    # Spain
    ("spain", "Spain"),
    ("spanish", "Spain"),
    ("carlist", "Spain"),
    ("cristinos", "Spain"),
    ("christinos", "Spain"),
    ("legitimist", "Spain"),
    
    # Italy
    ("italy", "Italy"),
    ("italian", "Italy"),
    ("sardinia", "Italy"),
    ("piedmont", "Italy"),
    ("sicil", "Italy"),
    ("papal", "Italy"),
    ("tuscany", "Italy"),
    ("venetian", "Italy"),
    ("venice", "Italy"),
    ("genoa", "Italy"),
    ("naples", "Italy"),
    ("garibaldi", "Italy"),
    ("redshirts", "Italy"),
    
    # Turkey
    ("turkey", "Turkey"),
    ("turkish", "Turkey"),
    ("turk", "Turkey"),
    ("ottoman", "Turkey"),
    
    # China
    ("china", "China"),
    ("chinese", "China"),
    ("qing", "China"),
    ("ming", "China"),
    ("taiping", "China"),
    ("manchuria", "China"),
    ("manchukuo", "China"),
    ("wu beifu", "China"),
    ("zhili", "China"),
    ("anhui", "China"),
    ("fengtian", "China"),
    ("zhang zuolin", "China"),
    ("feng yuxiang", "China"),
    ("boxer", "China"),
    ("formosa", "China"),
    ("sun zhuanfang", "China"),
    
    # Japan
    ("japan", "Japan"),
    ("japanese", "Japan"),
    ("tokugawa", "Japan"),
    ("satsuma", "Japan"),
    ("choshu", "Japan"),
    ("aizu", "Japan"),
    ("chosu", "Japan"),
    
    # India
    ("india", "India"),
    ("indian", "India"),
    ("maratha", "India"),
    ("mughal", "India"),
    ("sikh", "India"),
    ("mysore", "India"),
    ("hyderabad", "India"),
    ("bengal", "India"),
    ("punjab", "India"),
    ("arcot", "India"),
    ("indore", "India"),
    ("poona", "India"),
    ("rajput", "India"),
    ("gwalior", "India"),
    ("jhansi", "India"),
    ("peshwa", "India"),
    ("haryana", "India"),
    ("hariana", "India"),
    ("jaipur", "India"),
    ("awah", "India"),
    ("bana", "India"),
    ("banpur", "India"),
    ("berar", "India"),
    ("hansi", "India"),
    ("rohilla", "India"),
    ("ragunath rao", "India"),
    ("nizam-ul-mulk", "India"),
    ("mir jafar", "India"),
    ("governor of bihar", "India"),
    
    # Iran
    ("iran", "Iran"),
    ("persia", "Iran"),
    ("persian", "Iran"),
    ("qajar", "Iran"),
    ("zand", "Iran"),
    ("nadir shah", "Iran"),
    ("karim khan", "Iran"),
    ("mohammad hasan khan", "Iran"),
    
    # Egypt
    ("egypt", "Egypt"),
    ("egyptian", "Egypt"),
    ("mamluke", "Egypt"),
    ("mamluk", "Egypt"),
    ("ali bey", "Egypt"),
    
    # Greece
    ("greece", "Greece"),
    ("greek", "Greece"),
    
    # Netherlands
    ("netherlands", "Netherlands"),
    ("dutch", "Netherlands"),
    
    # Austria
    ("austria", "Austria"),
    ("austrian", "Austria"),
    ("tyrolese", "Austria"),
    
    # Portugal
    ("portugal", "Portugal"),
    ("portuguese", "Portugal"),
    ("aflonso v", "Portugal"),
    ("miguelite", "Portugal"),
    
    # Sweden
    ("sweden", "Sweden"),
    ("swedish", "Sweden"),
    
    # Denmark
    ("denmark", "Denmark"),
    ("danish", "Denmark"),
    
    # Poland
    ("poland", "Poland"),
    ("polish", "Poland"),
    ("warsaw", "Poland"),
    
    # Switzerland
    ("swiss", "Switzerland"),
    ("switzerland", "Switzerland"),
    ("loyal cantons", "Switzerland"),
    
    # Belgium
    ("belgium", "Belgium"),
    ("belgian", "Belgium"),
    
    # Canada
    ("canada", "Canada"),
    ("canadian", "Canada"),
    ("quebec", "Canada"),
    ("riel", "Canada"),
    
    # Mexico
    ("mexico", "Mexico"),
    ("mexican", "Mexico"),
    ("yaqui", "Mexico"),
    ("huerta", "Mexico"),
    ("constitutionalist", "Mexico"),
    ("pancho villa", "Mexico"),
    ("diaz", "Mexico"),
    ("zapatistas", "Mexico"),
    
    # Brazil
    ("brazil", "Brazil"),
    ("brazilian", "Brazil"),
    ("canudos", "Brazil"),
    
    # Argentina
    ("argentin", "Argentina"),
    ("buenos aires", "Argentina"),
    ("manuel de rosas", "Argentina"),
    ("buenos fries", "Argentina"),
    
    # Chile
    ("chile", "Chile"),
    ("chilian", "Chile"),
    
    # Colombia
    ("colomb", "Colombia"),
    ("new granada", "Colombia"),
    ("cauca", "Colombia"),
    ("obando", "Colombia"),
    ("ospina", "Colombia"),
    ("mosquera", "Colombia"),
    
    # Peru
    ("peru", "Peru"),
    ("peruv", "Peru"),
    ("inca", "Peru"),
    
    # Bolivia
    ("boliv", "Bolivia"),
    
    # Venezuela
    ("venez", "Venezuela"),
    
    # Paraguay
    ("parag", "Paraguay"),
    
    # Uruguay
    ("urug", "Uruguay"),
    ("colorado", "Uruguay"),
    ("blanco", "Uruguay"),
    ("oribe", "Uruguay"),
    ("fructuosa", "Uruguay"),
    
    # Ecuador
    ("ecuad", "Ecuador"),
    ("moreno faction", "Ecuador"),
    
    # Cuba
    ("cuba", "Cuba"),
    ("batista", "Cuba"),
    
    # South Africa
    ("south africa", "South Africa"),
    ("boer", "South Africa"),
    ("zulu", "South Africa"),
    ("xhosa", "South Africa"),
    ("transvaal", "South Africa"),
    ("cape colony", "South Africa"),
    ("ngqika", "South Africa"),
    
    # Morocco
    ("moroc", "Morocco"),
    ("riff", "Morocco"),
    ("rif ", "Morocco"),
    ("zaia", "Morocco"),
    ("rifs", "Morocco"),
    ("oulad djerir", "Morocco"),
    ("dawi mani", "Morocco"),
    
    # Algeria
    ("alger", "Algeria"),
    ("fln", "Algeria"),
    
    # Tunisia
    ("tunis", "Tunisia"),
    
    # Libya
    ("libya", "Libya"),
    ("tripoli", "Libya"),
    ("senussi", "Libya"),
    
    # Ethiopia
    ("ethiop", "Ethiopia"),
    ("abyssin", "Ethiopia"),
    ("oromo", "Ethiopia"),
    
    # Sudan
    ("sudan", "Sudan"),
    ("mahdi", "Sudan"),
    
    # Afghanistan
    ("afghan", "Afghanistan"),
    ("taliban", "Afghanistan"),
    ("mujahideen", "Afghanistan"),
    ("northern alliance", "Afghanistan"),
    ("sher ali", "Afghanistan"),
    ("azim khan", "Afghanistan"),
    ("abdur rahman", "Afghanistan"),
    ("mahmud shah", "Afghanistan"),
    ("shah shuja", "Afghanistan"),
    ("babrak", "Afghanistan"),
    ("masud", "Afghanistan"),
    ("zahman shah", "Afghanistan"),
    
    # Pakistan
    ("pakistan", "Pakistan"),
    ("baluchis", "Pakistan"),
    ("pathan", "Pakistan"),
    ("afridi", "Pakistan"),
    ("bhawalpur", "Pakistan"),
    ("chitral", "Pakistan"),
    ("sindh", "Pakistan"),
    
    # Bangladesh
    ("bangladesh", "Bangladesh"),
    
    # Vietnam
    ("viet", "Vietnam"),
    ("tay son", "Vietnam"),
    
    # Thailand
    ("thai", "Thailand"),
    ("siam", "Thailand"),
    
    # Myanmar
    ("burm", "Myanmar"),
    ("myan", "Myanmar"),
    ("mon", "Myanmar"),
    ("alaungpaya", "Myanmar"),
    
    # Indonesia
    ("indon", "Indonesia"),
    ("bali", "Indonesia"),
    ("aceh", "Indonesia"),
    ("belelung", "Indonesia"),
    ("sumatra", "Indonesia"),
    
    # Philippines
    ("phili", "Philippines"),
    ("moro", "Philippines"),
    
    # Australia
    ("austral", "Australia"),
    
    # New Zealand
    ("new zealand", "New Zealand"),
    ("maori", "New Zealand"),
    ("hauhau", "New Zealand"),
    ("kawiti", "New Zealand"),
    ("hone heke", "New Zealand"),
    
    # Iraq
    ("iraq", "Iraq"),
    
    # Saudi Arabia
    ("saudi", "Saudi Arabia"),
    ("wahhabi", "Saudi Arabia"),
    ("arab", "Saudi Arabia"),
    ("rashidi", "Saudi Arabia"),
    ("hashemite", "Saudi Arabia"),
    ("saud", "Saudi Arabia"),
    
    # Syria
    ("syri", "Syria"),
    
    # Israel
    ("isra", "Israel"),
    ("pasha of acre", "Israel"),
    ("zionist", "Israel"),
    
    # Jordan
    ("jordan", "Jordan"),
    
    # Lebanon
    ("leban", "Lebanon"),
    ("druze", "Lebanon"),
    
    # Yemen
    ("yemen", "Yemen"),
    
    # Ukraine
    ("ukrain", "Ukraine"),
    ("crimean", "Ukraine"),
    
    # Belarus
    ("belarus", "Belarus"),
    
    # Finland
    ("finla", "Finland"),
    ("finnish", "Finland"),
    
    # Hungary
    ("hungar", "Hungary"),
    
    # Romania
    ("roman", "Romania"),
    ("wallach", "Romania"),
    ("moldav", "Romania"),
    
    # Bulgaria
    ("bulgar", "Bulgaria"),
    
    # Serbia
    ("serbi", "Serbia"),
    
    # Croatia
    ("croat", "Croatia"),
    
    # Albania
    ("alban", "Albania"),
    
    # Armenia
    ("armen", "Armenia"),
    
    # Azerbaijan
    ("azerb", "Azerbaijan"),
    
    # Georgia
    ("georg", "Georgia"),
    
    # Nepal
    ("nepal", "Nepal"),
    ("gorkha", "Nepal"),
    ("gurkha", "Nepal"),
    
    # Sri Lanka
    ("sri lanka", "Sri Lanka"),
    ("ceylon", "Sri Lanka"),
    ("kandy", "Sri Lanka"),
    
    # Honduras
    ("hondur", "Honduras"),
    ("gutierrez", "Honduras"),
    ("tosta", "Honduras"),
    
    # El Salvador
    ("salvador", "El Salvador"),
    # Guatemala
    ("guatemal", "Guatemala"),
    # Nicaragua
    ("nicaragua", "Nicaragua"),
    # Costa Rica
    ("costa rica", "Costa Rica"),
    ("alajuela", "Costa Rica"),
    ("heredia", "Costa Rica"),
    
    # Haiti
    ("haiti", "Haiti"),
    # Dominican Republic
    ("dominican", "Dominican Republic"),
    # Eritrea
    ("eritrea", "Eritrea"),
    # Chad
    ("chad", "Chad"),
    # Estonia
    ("estonia", "Estonia"),
    # Montenegro
    ("montenegro", "Montenegro"),
    # Bosnia
    ("bosnia", "Bosnia and Herzegovina"),
    ("republika srpska", "Bosnia and Herzegovina"),
    ("republika serbska", "Bosnia and Herzegovina"),
    # Ghana
    ("ashanti", "Ghana"),
    # Benin
    ("dahomey", "Benin"),
    ("benin", "Benin"),
    # Zimbabwe
    ("matabele", "Zimbabwe"),
    ("rhodesia", "Zimbabwe"),
    # Guinea
    ("mandingo", "Guinea"),
    # Namibia
    ("herero", "Namibia"),
    ("nama", "Namibia"),
    # Palestine
    ("palestin", "Palestine"),
    # Somalia
    ("somali", "Somalia"),
    # Norway
    ("norway", "Norway"),
    # Oman
    ("oman", "Oman"),
    ("muscat", "Oman"),
    ("bu ali", "Oman"),
    
    # Laos
    ("lao", "Laos"),
    # Lesotho
    ("basoth", "Lesotho"),
    ("basuth", "Lesotho"),
    ("baputhi", "Lesotho"),
    # Latvia
    ("latvia", "Latvia"),
    # Mauritania
    ("mauritania", "Mauritania"),
    # Kuwait
    ("kuwait", "Kuwait"),
    # Tanzania
    ("tanzania", "Tanzania"),
    # Ireland
    ("ireland", "Ireland"),
    ("irish", "Ireland"),
    ("ira", "Ireland"),
    # Uganda
    ("uganda", "Uganda"),
    ("bunyoro", "Uganda"),
    # Angola
    ("angola", "Angola"),
    ("unita", "Angola"),
    ("mpla", "Angola"),
    # Uzbekistan
    ("uzbek", "Uzbekistan"),
    ("kokand", "Uzbekistan"),
    ("khiva", "Uzbekistan"),
    ("bokhara", "Uzbekistan"),
    ("bukhara", "Uzbekistan"),
    # Brunei
    ("brunei", "Brunei"),
    # Nigeria
    ("nigeria", "Nigeria"),
    ("biafra", "Nigeria"),
    # Madagascar
    ("madagas", "Madagascar"),
    # Lithuania
    ("lithuania", "Lithuania"),
    # Qatar
    ("qatar", "Qatar"),
    # Cambodia
    ("cambodia", "Cambodia"),
    ("khmer rouge", "Cambodia"),
]

def normalize_to_sovereign(name):
    """
    Normalizes a participant name to one or more modern sovereign states.
    Returns a list of country names. Returns [] if the participant should be ignored/excluded.
    """
    name_lower = str(name).lower().strip()
    
    # Exclude non-combatants/invalid/coalitions/non-sovereign groups
    if name_lower in [
        "draw", "massacre", "none", "unknown", "indecisive", "minor", "nan", "null", 
        "united nations", "nato", "incident", "civilians", "white settlers", 
        "allies", "international brigades", "native allies", "imperial army", 
        "accidental incident", "liberals", "federalists", "loyalists", 
        "royalist rebels", "conservative rebels", "conservatives", "nationalists", 
        "republicans", "conventionists", "centralists", "incident", "loyalist militia",
        "parliamentarians", "royalists", "whites", "redshirts", "guerillas",
        "rebel forces", "government forces", "insurgents", "rebels", "mutineers"
    ]:
        return []
        
    # Check exact map first
    if name_lower in EXACT_MAP:
        res = EXACT_MAP[name_lower]
        return [res] if isinstance(res, str) else res
        
    # Yugoslavia special splitting
    if "yugoslavia" in name_lower:
        return ["Serbia", "Croatia", "Slovenia", "Bosnia and Herzegovina", "Montenegro", "North Macedonia", "Kosovo"]
        
    # Czechoslovakia special splitting
    if "czechoslovakia" in name_lower:
        return ["Czech Republic", "Slovakia"]
        
    # Austria-Hungary special splitting
    if "austria-hungary" in name_lower or "austro-hungarian" in name_lower or "habsburg empire" in name_lower:
        return ["Austria", "Hungary"]
        
    # Special Korea matching
    if "korea" in name_lower:
        if "north" in name_lower:
            return ["North Korea"]
        elif "south" in name_lower:
            return ["South Korea"]
        else:
            return ["North Korea", "South Korea"]
            
    # Special Vietnam matching
    if "viet" in name_lower:
        return ["Vietnam"]
        
    # Special Barbary matching
    if "barbary" in name_lower:
        return ["Morocco", "Algeria", "Tunisia", "Libya"]
        
    # Native American vs India logic
    if "indian" in name_lower or "india" in name_lower:
        if any(term in name_lower for term in ["mutineer", "mutiny", "rebel", "rebellion", "prince", "king", "east india company", "maratha", "mughal", "sikh", "mysore", "hyderabad", "bengal", "punjab", "arcot", "indore", "poona", "gwalior", "jhansi", "peshwa", "haryana", "jaipur"]):
            return ["India"]
        elif "peruvian" in name_lower:
            return ["Peru"]
        elif "araucan" in name_lower:
            return ["Chile", "Argentina"]
        elif "lenca" in name_lower:
            return ["Honduras"]
        elif "cakchiquel" in name_lower:
            return ["Guatemala"]
        else:
            return ["United States"]
            
    # Check stems
    for stem, country in STEMS:
        if stem in name_lower:
            if country == '["Austria", "Hungary"]':
                return ["Austria", "Hungary"]
            return [country]
            
    return []

def clean_country_name(name):
    """
    Cleans general spaces and quotes from raw names before normalization.
    """
    if pd.isna(name):
        return None
    name_str = str(name).strip().strip('"').strip("'").strip()
    if not name_str:
        return None
    return name_str

def extract_countries(cell_val):
    """
    Splits combatant cells by comma or semicolon and returns unique cleaned names.
    """
    if pd.isna(cell_val):
        return []
    parts = re.split(r'[,;]', str(cell_val))
    cleaned_list = []
    for p in parts:
        cleaned = clean_country_name(p)
        if cleaned:
            cleaned_list.append(cleaned)
    return list(dict.fromkeys(cleaned_list))

def parse_year(year_val):
    """
    Parses year value representing the max year of conflict (handling BC/ranges).
    """
    if pd.isna(year_val):
        return None
    val_str = str(year_val).strip()
    matches = re.findall(r'-?\d+', val_str)
    if not matches:
        return None
    years = [int(m) for m in matches]
    return max(years)

def load_and_clean_data(csv_path):
    """
    Loads raw war history CSV, identifies combatants, cleans their names,
    and returns a cleaned battle DataFrame with Side_A_Cleaned and Side_B_Cleaned columns.
    """
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"CSV file not found at: {csv_path}")
        
    df = pd.read_csv(csv_path)
    cleaned_rows = []
    
    for idx, row in df.iterrows():
        p1 = row.get('Participant 1')
        p2 = row.get('Participant 2')
        w = row.get('Winner')
        l = row.get('Loser')
        
        side_a_list = []
        side_b_list = []
        
        if pd.notnull(p1) and pd.notnull(p2):
            side_a_list = extract_countries(p1)
            side_b_list = extract_countries(p2)
        elif pd.notnull(w) and pd.notnull(l):
            w_str = str(w).lower().strip()
            if w_str not in ['draw', 'indecisive', 'unknown', 'none']:
                side_a_list = extract_countries(w)
                side_b_list = extract_countries(l)
                
        if side_a_list and side_b_list:
            row_dict = row.to_dict()
            row_dict['Side_A_Cleaned'] = ",".join(side_a_list)
            row_dict['Side_B_Cleaned'] = ",".join(side_b_list)
            cleaned_rows.append(row_dict)
            
    df_cleaned = pd.DataFrame(cleaned_rows)
    if 'ID' in df_cleaned.columns:
        df_cleaned = df_cleaned.drop_duplicates(subset=['ID'])
    else:
        df_cleaned = df_cleaned.drop_duplicates()
        
    return df_cleaned

def filter_by_date(df, num_years=300):
    """
    Filters conflicts from the last num_years years (relative to the current year).
    """
    current_year = datetime.now().year
    start_year = current_year - num_years
    
    parsed_years = []
    keep_indices = []
    
    for idx, row in df.iterrows():
        year_val = row.get('Year')
        parsed_yr = parse_year(year_val)
        if parsed_yr is not None and parsed_yr >= start_year:
            keep_indices.append(idx)
            parsed_years.append(parsed_yr)
            
    df_filtered = df.loc[keep_indices].copy()
    df_filtered['Parsed_Year'] = parsed_years
    return df_filtered

def normalize_dataset(df):
    """
    Normalizes Side_A_Cleaned and Side_B_Cleaned columns to modern sovereign countries.
    Filters out any battles where either side contains zero normalized sovereign states.
    """
    normalized_rows = []
    
    for idx, row in df.iterrows():
        side_a_cleaned = str(row.get('Side_A_Cleaned', '')).split(',')
        side_b_cleaned = str(row.get('Side_B_Cleaned', '')).split(',')
        
        side_a_norm = []
        for c in side_a_cleaned:
            norm_res = normalize_to_sovereign(c)
            side_a_norm.extend(norm_res)
            
        side_b_norm = []
        for c in side_b_cleaned:
            norm_res = normalize_to_sovereign(c)
            side_b_norm.extend(norm_res)
            
        # Remove duplicates while preserving order
        side_a_norm = list(dict.fromkeys(side_a_norm))
        side_b_norm = list(dict.fromkeys(side_b_norm))
        
        # Only keep row if both sides contain at least one valid sovereign country
        if side_a_norm and side_b_norm:
            row_dict = row.to_dict()
            row_dict['Side_A_Normalized'] = ",".join(side_a_norm)
            row_dict['Side_B_Normalized'] = ",".join(side_b_norm)
            normalized_rows.append(row_dict)
            
    return pd.DataFrame(normalized_rows)

def build_conflict_graph(df):
    """
    Builds a NetworkX Graph representing direct war conflicts.
    Nodes are modern sovereign countries, edges are direct wars.
    Weight = total number of military conflicts between the two countries.
    """
    G = nx.Graph()
    
    for idx, row in df.iterrows():
        side_a = [c.strip() for c in str(row['Side_A_Normalized']).split(',') if c.strip()]
        side_b = [c.strip() for c in str(row['Side_B_Normalized']).split(',') if c.strip()]
        
        # Create direct combatant links between opposing sides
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

def calculate_analytics(G):
    """
    Computes network metrics for nodes (sovereign states): centralities, degree, and regional hubs.
    """
    # Unique conflict partners count (Degree)
    degree_dict = dict(G.degree())
    most_connected = sorted(degree_dict.items(), key=lambda x: x[1], reverse=True)
    
    # Weighted conflict count (sum of all conflict counts per country)
    weighted_degree = {}
    for node in G.nodes():
        total_conflicts = sum(G[node][neighbor]['weight'] for neighbor in G[node])
        weighted_degree[node] = int(total_conflicts)
    most_conflicts = sorted(weighted_degree.items(), key=lambda x: x[1], reverse=True)
    
    # Centrality metrics for regional hubs
    deg_centrality = nx.degree_centrality(G)
    betweenness = nx.betweenness_centrality(G)
    
    components = list(nx.connected_components(G))
    num_components = len(components)
    component_sizes = [len(c) for c in components]
    largest_component_size = max(component_sizes) if component_sizes else 0
    
    analytics = {
        'most_connected': most_connected,
        'most_conflicts': most_conflicts,
        'degree_centrality': sorted(deg_centrality.items(), key=lambda x: x[1], reverse=True),
        'betweenness_centrality': sorted(betweenness.items(), key=lambda x: x[1], reverse=True),
        'num_components': num_components,
        'largest_component_size': largest_component_size
    }
    return analytics

def visualize_pyvis(G, output_html_path):
    """
    Generates a premium dark-themed static 2D interactive HTML visualization of the country graph.
    Node positions are pre-calculated in 2D space using spring layout, and client-side physics is disabled.
    """
    net = Network(notebook=False, height="800px", width="100%", bgcolor="#0d1117", font_color="white")
    
    # Pre-calculate positions using networkx spring layout so they are nicely distributed in 2D space
    pos = nx.spring_layout(G, k=0.55, iterations=100, seed=42)
    
    # Compute degrees for scaling
    degree_dict = dict(G.degree())
    max_degree = max(degree_dict.values()) if degree_dict else 1
    
    # Add nodes
    for node in G.nodes():
        deg = degree_dict[node]
        # Scaling node size based on connections
        size = 3 + (deg / max_degree) * 12
        
        # Calculate total conflicts for tooltip
        total_conflicts = sum(int(G[node][neighbor]['weight']) for neighbor in G[node])
        
        # Get pre-calculated coordinates (scale up from [-1, 1] range to fit visual canvas)
        x_coord = float(pos[node][0]) * 3500
        y_coord = float(pos[node][1]) * 3500
        
        net.add_node(
            node,
            label=node,
            title=f"Country: {node}<br>Conflict Partners: {deg}<br>Total Direct Conflicts: {total_conflicts}",
            size=size,
            x=x_coord,
            y=y_coord,
            color="#58a6ff" # Premium GitHub blue
        )
        
    # Add edges
    for u, v, data in G.edges(data=True):
        weight = data.get('weight', 1.0)
        # Scaled thickness based on conflict count
        width = 1.0 + np.log1p(weight) * 2.5
        net.add_edge(
            u,
            v,
            value=weight,
            width=width,
            title=f"{u} vs {v} ({int(weight)} conflicts)",
            color="#ff7b72" # Premium GitHub soft red
        )
        
    # Disable client-side physics entirely for a clean, static 2D representation
    physics_options = """
    var options = {
      "physics": {
        "enabled": false
      },
      "interaction": {
        "hover": true,
        "navigationButtons": true,
        "keyboard": true
      }
    }
    """
    net.set_options(physics_options)
    net.save_graph(output_html_path)

def visualize_matplotlib(G, output_png_path):
    """
    Renders a high-resolution static PNG graph with dark theme styling.
    Node size reflects degree centrality; edge width matches conflict weight.
    """
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(20, 16), dpi=200)
    
    # Calculate sizes
    degree_dict = dict(G.degree())
    node_sizes = [30 + degree_dict[node] * 6 for node in G.nodes()]
    
    # Calculate widths based on weights
    edge_weights = [G[u][v]['weight'] for u, v in G.edges()]
    max_w = max(edge_weights) if edge_weights else 1
    edge_widths = [1.0 + (w / max_w) * 6.0 for w in edge_weights]
    
    # Layout algorithm
    pos = nx.spring_layout(G, k=0.55, iterations=100, seed=42)
    
    # Draw edges
    nx.draw_networkx_edges(
        G, pos,
        edge_color='#ff7b72',
        alpha=0.35,
        width=edge_widths,
        ax=ax
    )
    
    # Draw nodes
    nx.draw_networkx_nodes(
        G, pos,
        node_color='#58a6ff',
        node_size=node_sizes,
        alpha=0.85,
        ax=ax
    )
    
    # Labels with background boxes to prevent overlapping text and backgrounds
    labels = {node: node for node in G.nodes()}
    nx.draw_networkx_labels(
        G, pos,
        labels=labels,
        font_size=8,
        font_color='white',
        font_weight='bold',
        ax=ax,
        bbox=dict(boxstyle="round,pad=0.25", fc="#0d1117", ec="none", alpha=0.75)
    )
    
    ax.set_title("Geopolitical Conflict Network of Sovereign States (Past 300 Years)", fontsize=20, color='white', fontweight='bold', pad=25)
    ax.axis('off')
    
    plt.tight_layout()
    plt.savefig(output_png_path, bbox_inches='tight', facecolor='#0d1117')
    plt.close()
