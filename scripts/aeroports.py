"""Villes qui ont plusieurs aéroports : code de ville -> aéroports.
Le calendrier de Google n'accepte qu'un seul aéroport (le premier de la liste, le principal) :
l'essai du 29 décembre 2026 a montré que « CDG,ORY » et « PAR » ne donnent aucun résultat, mais « CDG » oui."""
AEROPORTS = {
    "PAR": "CDG,ORY", "LON": "LHR,LGW,STN,LTN,LCY", "NYC": "JFK,EWR,LGA", "ROM": "FCO,CIA",
    "MIL": "MXP,LIN,BGY", "TYO": "NRT,HND", "BJS": "PEK,PKX", "OSA": "KIX,ITM", "SEL": "ICN,GMP",
    "CHI": "ORD,MDW", "BUE": "EZE,AEP", "SAO": "GRU,CGH,VCP", "RIO": "GIG,SDU", "STO": "ARN,BMA",
}
# Sens inverse : aéroport -> code de ville
VILLE_DE = {a: v for v, liste in AEROPORTS.items() for a in liste.split(",")}
