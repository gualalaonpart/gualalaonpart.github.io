"""Test unique (1 jeton) : que dit Google Flights du « prix normal » d'une route ?
Usage : python scripts/test-google-prix.py YUL MDE 2027-03-26 2027-04-04
Écrit data/test-google-prix.json (seulement price_insights, jamais la clé)."""
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jetons

RACINE = Path(__file__).resolve().parent.parent
o, d, dep, ret = sys.argv[1:5]
cle = os.environ["SERPAPI_KEY"].strip()
p = {"engine": "google_flights", "departure_id": o, "arrival_id": d, "outbound_date": dep,
     "return_date": ret, "currency": "CAD", "hl": "fr", "gl": "ca", "type": "1", "api_key": cle}
try:
    with urllib.request.urlopen("https://serpapi.com/search.json?" + urllib.parse.urlencode(p), timeout=90) as r:
        res = json.load(r)
except Exception as e:
    sys.exit(f"Recherche impossible ({type(e).__name__}).")
ins = res.get("price_insights")
meilleurs = [v.get("price") for v in (res.get("best_flights") or [])][:3]
sortie = {"route": f"{o}-{d}", "dates": [dep, ret], "price_insights": ins,
          "prix_meilleurs_vols": meilleurs, "erreur": res.get("error")}
(RACINE / "data" / "test-google-prix.json").write_text(json.dumps(sortie, ensure_ascii=False, indent=2), encoding="utf-8")
print("price_insights présent :", bool(ins))
if ins:
    print("clés :", sorted(ins.keys()))
    print("historique :", len(ins.get("price_history") or []), "points")
jetons.mettre_a_jour(cle)
