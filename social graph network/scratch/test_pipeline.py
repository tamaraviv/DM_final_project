import pandas as pd
import numpy as np
import re
import os
from collections import Counter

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
}

def normalize_to_sovereign(name):
    name_lower = name.lower().strip()
    
    # Exclude non-combatants/invalid/coalitions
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
        
    # Check exact map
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

# Test run:
df = pd.read_csv("cleaned_wars_history.csv")
print("Total raw rows:", len(df))
