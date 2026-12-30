"""Essai SerpApi (temporaire) : montre ce que le service renvoie. N'affiche jamais la clé."""
import json, os, urllib.parse, urllib.request
CLE = os.environ.get("SERPAPI_KEY", "").strip()
if not CLE:
    raise SystemExit("Clé SERPAPI_KEY absente.")
def get(chemin, **p):
    p["api_key"] = CLE
    try:
        with urllib.request.urlopen(f"https://serpapi.com/{chemin}?{urllib.parse.urlencode(p)}", timeout=90) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        return {"error": f"{type(e).__name__} {getattr(e, 'code', '')}"}
def restantes():
    c = get("account")
    return c.get("total_searches_left", c.get("plan_searches_left", c.get("error")))
print("Recherches restantes avant :", restantes())
d = get("search.json", engine="google_flights_deals", departure_id="YUL,YQB,YOW", currency="CAD", gl="ca", hl="fr", type=1, trip_length="3,21")
print("Aubaines : erreur =", d.get("error"), "| clés =", [k for k in d.keys() if k not in ("search_metadata",)][:8])
lst = d.get("deals") or d.get("flights") or d.get("destinations") or []
print("Nombre d'aubaines :", len(lst))
for x in lst[:12]:
    print(" -", x.get("departure_airport_code"), "->", x.get("arrival_airport_code"), x.get("name"), x.get("price"), "moy.", x.get("average_price"), "rabais", x.get("discount_percentage"), x.get("outbound_date"), x.get("return_date"), x.get("stops"), x.get("airline"))
print("Recherches restantes après les aubaines :", restantes())
c = get("search.json", engine="google_flights_calendar", departure_id="YUL", arrival_id="LAS", date_range_start="2027-01-15", date_range_end="2027-07-31", round_trip_days=5, currency="CAD", gl="ca", hl="fr")
pr = c.get("prices") or []
print("Calendrier YUL-LAS : erreur =", c.get("error"), "| dates =", len(pr), "| prix de", min((x.get("price") or 0) for x in pr) if pr else None, "à", max((x.get("price") or 0) for x in pr) if pr else None)
for x in sorted(pr, key=lambda z: z.get("price") or 9e9)[:6]:
    print("  ", x.get("outbound_date"), x.get("return_date"), x.get("price"))
print("Recherches restantes après le calendrier :", restantes())
