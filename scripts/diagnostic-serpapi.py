"""Essai temporaire : villes à plusieurs aéroports et filtre d'escales. N'affiche jamais la clé."""
import json, os, urllib.parse, urllib.request
CLE = os.environ.get("SERPAPI_KEY", "").strip()
def get(**p):
    p["api_key"] = CLE
    try:
        with urllib.request.urlopen("https://serpapi.com/search.json?" + urllib.parse.urlencode(p), timeout=90) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {"error": f"{type(e).__name__} {getattr(e, 'code', '')}"}
def resume(nom, rep):
    pr = rep.get("prices") or []
    print(nom, "| erreur:", rep.get("error"), "| dates:", len(pr), "| prix:", (min(x['price'] for x in pr), max(x['price'] for x in pr)) if pr else None)
    return pr
base = dict(engine="google_flights_calendar", departure_id="YUL", date_range_start="2027-02-01", date_range_end="2027-05-31", round_trip_days=7, type=1, currency="CAD", gl="ca", hl="fr")
resume("Paris : CDG seul (au plus 1 escale)", get(arrival_id="CDG", stops=2, **base))
resume("Paris : code de ville PAR (au plus 1 escale)", get(arrival_id="PAR", stops=2, **base))
