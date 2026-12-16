import json, os, time, urllib.request, urllib.parse
from datetime import date

TOKEN = os.environ.get("TRAVELPAYOUTS_TOKEN", "")
ORIGINS = ["YUL", "YQB", "YOW"]
DESTINATIONS = [
    "PAR", "LON", "ROM", "LIS", "MAD", "BCN", "AMS", "DUB", "ATH", "IST", "CUN", "PUJ", "MEX", "BKK", "TYO",
    "MIL", "BER", "MUC", "VIE", "PRG", "BUD", "CPH", "ZRH", "BRU", "EDI", "NCE", "OPO", "VCE", "NAP", "DXB", "DEL", "SEL", "SIN", "HKG", "MNL", "SGN", "SYD", "CMN", "RAK", "CAI", "HAV", "VRA", "SJO", "PTY", "BOG", "LIM", "SCL", "BUE", "SAO", "RIO", "SXM", "MBJ", "NAS", "PVR", "SJD",
    "DPS", "HKT", "CNX", "KBV", "USM", "KUL", "HAN", "DAD", "BJS", "SHA", "TPE", "OSA", "CMB", "MLE", "KTM", "BOM", "GOI", "JKT", "CEB", "AKL", "MEL", "PPT", "NAN", "JNB", "CPT", "NBO", "ZNZ", "DKR", "ABJ", "DLA", "TUN", "ALG", "ADD", "MRU", "RUN", "TNR", "HRG", "SSH", "AMM", "DOH", "AUH", "AGP", "PMI", "IBZ", "TFS", "LPA", "SVQ", "VLC", "FAO", "FLR", "WAW", "KRK", "HEL", "OSL", "STO", "KEF", "MAN", "LYS", "MRS", "GVA", "SPU", "DBV", "HER", "JTR", "MLA", "OTP", "SOF", "BEG", "LCA", "TLL", "NYC", "LAX", "MIA", "LAS", "SFO", "MCO", "FLL", "HNL", "BOS", "CHI", "SDQ", "POP", "SJU", "AUA", "CUR", "BGI", "UVF", "PTP", "FDF", "CZM", "MID", "GDL", "UIO", "CUZ", "MDE", "CTG", "SAL", "LIR", "GUA",
]
FILE = "data/prices.json"


def fetch(origin, dest):
    params = urllib.parse.urlencode({
        "origin": origin, "destination": dest, "one_way": "false",
        "currency": "cad", "sorting": "price", "limit": 1,
    })
    url = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates?" + params
    req = urllib.request.Request(url, headers={"X-Access-Token": TOKEN})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    if not TOKEN:
        print("Token manquant.")
        return
    os.makedirs("data", exist_ok=True)
    history = []
    if os.path.exists(FILE):
        with open(FILE, encoding="utf-8") as f:
            history = json.load(f)

    today = date.today().isoformat()
    found = 0
    for o in ORIGINS:
        for d in DESTINATIONS:
            try:
                res = fetch(o, d)
                rows = res.get("data") or []
                if rows:
                    x = rows[0]
                    history.append({
                        "checked": today, "origin": o, "destination": d,
                        "price": x.get("price"),
                        "departure_at": x.get("departure_at"),
                        "return_at": x.get("return_at"),
                        "transfers": x.get("transfers"),
                        "airline": x.get("airline"),
                    })
                    found += 1
                    print(o, d, x.get("price"), "CAD")
                else:
                    print(o, d, "aucun résultat")
            except Exception as e:
                print(o, d, "erreur:", str(e)[:100])
            time.sleep(0.5)

    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=1)
    print("Terminé:", found, "prix enregistrés.")


main()
