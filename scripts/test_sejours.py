"""Test ponctuel : combien de séjours (7 à 30 jours) le cache de
Travelpayouts nous donne-t-il pour quelques routes populaires ?

N'écrit rien dans l'historique. Les résultats s'affichent dans le journal
de l'exécution.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import date

ROUTES = [("YUL", "PVR"), ("YUL", "CUN"), ("YUL", "PUJ"), ("YUL", "PAR"),
          ("YUL", "LIS"), ("YUL", "BKK")]
MOIS = ["2027-01", "2027-02", "2027-03", "2027-04"]
DUREE_MIN, DUREE_MAX = 7, 30
URL = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"


def appel(token, origine, destination, mois):
    params = urllib.parse.urlencode({
        "origin": origine, "destination": destination,
        "departure_at": mois, "one_way": "false", "unique": "false",
        "sorting": "price", "currency": "cad", "limit": 100,
    })
    req = urllib.request.Request(f"{URL}?{params}",
                                 headers={"X-Access-Token": token})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def duree(o):
    try:
        d = date.fromisoformat(o["departure_at"][:10])
        r = date.fromisoformat(o["return_at"][:10])
        return (r - d).days
    except Exception:
        return None


def main():
    token = os.environ.get("TRAVELPAYOUTS_TOKEN", "").strip()
    if not token:
        print("Jeton absent.")
        sys.exit(1)
    for origine, dest in ROUTES:
        sejours = {}
        print(f"\n=== {origine} -> {dest} ===")
        for mois in MOIS:
            try:
                rep = appel(token, origine, dest, mois)
            except Exception as e:
                print(f"{mois} : erreur ({type(e).__name__})")
                time.sleep(0.5)
                continue
            offres = rep.get("data") or []
            bons = 0
            for o in offres:
                n = duree(o)
                if n is not None and DUREE_MIN <= n <= DUREE_MAX:
                    sejours[(o["departure_at"][:10], o["return_at"][:10])] = o["price"]
                    bons += 1
            print(f"{mois} : {len(offres)} offres renvoyées, {bons} séjours de {DUREE_MIN} à {DUREE_MAX} jours")
            time.sleep(0.5)
        if sejours:
            prix = sorted(sejours.values())
            print(f"TOTAL {origine}-{dest} : {len(sejours)} séjours distincts, de {prix[0]} $ à {prix[-1]} $")
            for (d, r), p in sorted(sejours.items(), key=lambda x: x[1])[:3]:
                print(f"   ex. {d} au {r} : {p} $")
        else:
            print(f"TOTAL {origine}-{dest} : 0 séjour")


if __name__ == "__main__":
    main()
