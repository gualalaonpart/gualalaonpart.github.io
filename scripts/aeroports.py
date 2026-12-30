"""Villes qui ont plusieurs aéroports : code de ville -> aéroports (le principal en premier).
Le calendrier de Google n'accepte qu'un seul aéroport à la fois : l'essai du 29 décembre 2026
a montré que « CDG,ORY » et « PAR » ne donnent aucun résultat, mais « CDG » oui.
La liste complète sert à reconnaître les aubaines de Google (qui parle en aéroports)."""
AEROPORTS = {
    "PAR": "CDG,ORY,BVA",            # Paris
    "LON": "LHR,LGW,STN,LTN,LCY",    # Londres
    "NYC": "JFK,EWR,LGA",            # New York
    "ROM": "FCO,CIA",                # Rome
    "MIL": "MXP,LIN,BGY",            # Milan
    "TYO": "NRT,HND",                # Tokyo
    "OSA": "KIX,ITM",                # Osaka
    "SEL": "ICN,GMP",                # Séoul
    "BJS": "PEK,PKX",                # Pékin
    "SHA": "PVG,SHA",                # Shanghai
    "JKT": "CGK,HLP",                # Jakarta
    "BKK": "BKK,DMK",                # Bangkok
    "DXB": "DXB,DWC",                # Dubaï
    "IST": "IST,SAW",                # Istanbul
    "MOW": "SVO,DME,VKO",            # Moscou
    "STO": "ARN,BMA",                # Stockholm
    "BUE": "EZE,AEP",                # Buenos Aires
    "SAO": "GRU,CGH,VCP",            # São Paulo
    "RIO": "GIG,SDU",                # Rio de Janeiro
    "CHI": "ORD,MDW",                # Chicago
    "WAS": "IAD,DCA,BWI",            # Washington
    "LAX": "LAX,BUR,LGB,SNA,ONT",    # Los Angeles
    "SFO": "SFO,OAK,SJC",            # San Francisco
    "MIA": "MIA,FLL",                # Miami
    "BRU": "BRU,CRL",                # Bruxelles
    "VCE": "VCE,TSF",                # Venise
    "YTO": "YYZ,YTZ",                # Toronto
}
# Sens inverse : aéroport -> code de ville
VILLE_DE = {a: v for v, liste in AEROPORTS.items() for a in liste.split(",") if a != v}
