"""UNE SEULE LISTE pour tout le système.
1) DESTINATIONS : les destinations surveillées chaque jour (collecte, détection, séjours).
2) AEROPORTS : les villes à plusieurs aéroports, code de ville -> aéroports (le principal en premier).
Le calendrier de Google n'accepte qu'un seul aéroport à la fois : l'essai du 29 décembre 2026
a montré que « CDG,ORY » et « PAR » ne donnent aucun résultat, mais « CDG » oui.
La liste complète sert à reconnaître les aubaines de Google (qui parle en aéroports)."""
DESTINATIONS = [
    "PAR", "LON", "ROM", "LIS", "MAD", "BCN", "AMS", "DUB", "ATH", "IST", "CUN", "PUJ", "MEX", "BKK", "TYO",
    "MIL", "BER", "MUC", "VIE", "PRG", "BUD", "CPH", "ZRH", "BRU", "EDI", "NCE", "OPO", "VCE", "NAP", "DXB", "DEL", "SEL", "SIN", "HKG", "MNL", "SGN", "SYD", "CMN", "RAK", "CAI", "HAV", "VRA", "SJO", "PTY", "BOG", "LIM", "SCL", "BUE", "SAO", "RIO", "SXM", "MBJ", "NAS", "PVR", "SJD",
    "DPS", "HKT", "CNX", "KBV", "USM", "KUL", "HAN", "DAD", "BJS", "SHA", "TPE", "OSA", "CMB", "MLE", "KTM", "BOM", "GOI", "JKT", "CEB", "AKL", "MEL", "PPT", "NAN", "JNB", "CPT", "NBO", "ZNZ", "DKR", "ABJ", "DLA", "TUN", "ALG", "ADD", "MRU", "RUN", "TNR", "HRG", "SSH", "AMM", "DOH", "AUH", "AGP", "PMI", "IBZ", "TFS", "LPA", "SVQ", "VLC", "FAO", "FLR", "WAW", "KRK", "HEL", "OSL", "STO", "KEF", "MAN", "LYS", "MRS", "GVA", "SPU", "DBV", "HER", "JTR", "MLA", "OTP", "SOF", "BEG", "LCA", "TLL", "NYC", "LAX", "MIA", "LAS", "SFO", "MCO", "FLL", "HNL", "BOS", "CHI", "SDQ", "POP", "SJU", "AUA", "CUR", "BGI", "UVF", "PTP", "FDF", "CZM", "MID", "GDL", "UIO", "CUZ", "MDE", "CTG", "SAL", "LIR", "GUA",
    "MZT", "ZIH", "HUX", "CCC", "CYO", "HOG", "SNU", "LRM", "KIN", "PLS", "RTB", "BZE", "ADZ",
    "TPA", "PBI", "RSW", "PHX", "SEA", "ATL",
    "FRA", "AYT", "PDL", "FNC", "JMK", "RHO", "CFU", "BLQ", "BIO", "GLA", "AGA",
    "BNE", "PER",
]
# Enlève les doublons éventuels en gardant l'ordre
DESTINATIONS = list(dict.fromkeys(DESTINATIONS))

# Villes à plusieurs aéroports (le principal en premier)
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


# Destinations lointaines (Asie, Océanie, Afrique, Moyen-Orient, océan Indien, Hawaï) :
# 2 escales y sont normales, donc le classement ne retire pas de points pour 2 escales.
LOINTAINES = {
    "BKK", "TYO", "DXB", "DEL", "SEL", "SIN", "HKG", "MNL", "SGN", "SYD", "CMN", "RAK", "CAI",
    "DPS", "HKT", "CNX", "KBV", "USM", "KUL", "HAN", "DAD", "BJS", "SHA", "TPE", "OSA", "CMB",
    "MLE", "KTM", "BOM", "GOI", "JKT", "CEB", "AKL", "MEL", "PPT", "NAN", "JNB", "CPT", "NBO",
    "ZNZ", "DKR", "ABJ", "DLA", "TUN", "ALG", "ADD", "MRU", "RUN", "TNR", "HRG", "SSH", "AMM",
    "DOH", "AUH", "HNL", "BNE", "PER", "AGA",
}
