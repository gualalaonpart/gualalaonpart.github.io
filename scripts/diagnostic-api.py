"""Diagnostic temporaire : combien d'offres chaque service de prix renvoie (aucun secret affiché)."""
import json, os, urllib.parse, urllib.request
T = os.environ["TRAVELPAYOUTS_TOKEN"].strip()
B = "https://api.travelpayouts.com"
def get(chemin, **p):
    p = {k: v for k, v in p.items() if v is not None}
    r = urllib.request.Request(f"{B}{chemin}?{urllib.parse.urlencode(p)}", headers={"X-Access-Token": T})
    try:
        with urllib.request.urlopen(r, timeout=40) as x:
            return json.loads(x.read().decode())
    except Exception as e:
        return {"erreur": f"{type(e).__name__} {getattr(e, 'code', '')}"}
def resume(nom, rep):
    d = rep.get("data") if isinstance(rep, dict) else None
    if isinstance(d, dict):
        if all(isinstance(v, dict) for v in d.values()):  # v1 calendar / v2 par date
            offres = list(d.values())
        else:
            offres = [x for v in d.values() for x in (v.values() if isinstance(v, dict) else v)]
    else:
        offres = d or []
    prix = sorted(o.get("price") or o.get("value") for o in offres if isinstance(o, dict) and (o.get("price") or o.get("value")))
    dates = sorted({(o.get("depart_date") or o.get("departure_at") or "")[:10] for o in offres if isinstance(o, dict)})
    print(f"{nom} : {len(offres)} offres" + (f", prix {prix[0]} à {prix[-1]}, {len(dates)} dates de départ" if prix else "") + (f" {rep.get('erreur')}" if isinstance(rep, dict) and rep.get("erreur") else ""))
for o, d in [("YUL", "LAS"), ("YUL", "AUA"), ("YUL", "PAR")]:
    print("==", o, d)
    resume("v3 mois 2027-04 limit1000 unique=false", get("/aviasales/v3/prices_for_dates", origin=o, destination=d, departure_at="2027-04", one_way="false", currency="cad", limit=1000, unique="false", sorting="price"))
    resume("v3 sans date limit1000", get("/aviasales/v3/prices_for_dates", origin=o, destination=d, one_way="false", currency="cad", limit=1000, unique="false", sorting="price"))
    resume("v2 latest annee", get("/v2/prices/latest", origin=o, destination=d, currency="cad", period_type="year", limit=1000, sorting="price", trip_class=0, one_way="false"))
    resume("v1 calendar 2027-04", get("/v1/prices/calendar", origin=o, destination=d, depart_date="2027-04", calendar_type="departure_date", currency="cad"))
    resume("v2 month-matrix 2027-04", get("/v2/prices/month-matrix", origin=o, destination=d, month="2027-04-01", currency="cad", show_to_affiliates="false"))
