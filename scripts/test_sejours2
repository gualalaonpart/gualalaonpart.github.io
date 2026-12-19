"""Test D : peut-on trouver plus de séjours avec des requêtes plus ciblées ?

Méthode A : une requête par jour de départ (au lieu d'une par mois).
Méthode B : le calendrier de prix de Travelpayouts, avec une durée de séjour
            précise (7, 10, 14, 21 et 28 jours).

N'écrit rien dans l'historique. Les résultats s'affichent dans le journal.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta

ROUTES = [("YUL", "PVR"), ("YUL", "CUN"), ("YUL", "PAR")]
MOIS_A = (2027, 1)                 # méthode A : janvier 2027
MOIS_B = ["2027-01", "2027-02", "2027-03"]
DUREES_B = [7, 10, 14, 21, 28]
DUREE_MIN, DUREE_MAX = 7, 30
URL_A = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"
URL_B = "https://api.travelpayouts.com/v1/prices/calendar"


def get(token, url, params):
    req = urllib.request.Request(
        f"{url}?{urllib.parse.urlencode(params)}",
        headers={"X-Access-Token": token})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def duree(dep, ret):
    try:
        return (date.fromisoformat(ret[:10]) - date.fromisoformat(dep[:10])).days
    except Exception:
        return None


def methode_a(token, origine, dest):
    sejours = {}
    annee, mois = MOIS_A
    jour = date(annee, mois, 1)
    while jour.month == mois:
        try:
            rep = get(token, URL_A, {
                "origin": origine, "destination": dest,
                "departure_at": jour.isoformat(), "one_way": "false",
                "unique": "false", "sorting": "price", "currency": "cad",
                "limit": 50})
            for o in rep.get("data") or []:
                n = duree(o.get("departure_at") or "", o.get("return_at") or "")
                if n is not None and DUREE_MIN <= n <= DUREE_MAX:
                    sejours[(o["departure_at"][:10], o["return_at"][:10])] = o["price"]
        except Exception as e:
            print(f"   A {jour} : erreur ({type(e).__name__})")
        time.sleep(0.4)
        jour += timedelta(days=1)
    return sejours


def methode_b(token, origine, dest, apercu):
    sejours = {}
    for mois in MOIS_B:
        for d in DUREES_B:
            try:
                rep = get(token, URL_B, {
                    "origin": origine, "destination": dest,
                    "depart_date": mois, "calendar_type": "departure_date",
                    "trip_duration": d, "currency": "cad"})
            except urllib.error.HTTPError as e:
                print(f"   B {mois} {d}j : HTTP {e.code}")
                time.sleep(0.4)
                continue
            except Exception as e:
                print(f"   B {mois} {d}j : erreur ({type(e).__name__})")
                time.sleep(0.4)
                continue
            data = rep.get("data") or {}
            offres = data.values() if isinstance(data, dict) else data
            if apercu and offres:
                print("   exemple brut :", json.dumps(list(offres)[0])[:300])
                apercu = False
            for o in offres:
                dep, ret = o.get("departure_at"), o.get("return_at")
                if not dep or not ret:
                    continue
                n = duree(dep, ret)
                if n is not None and DUREE_MIN <= n <= DUREE_MAX:
                    sejours[(dep[:10], ret[:10])] = o.get("price")
            time.sleep(0.4)
    return sejours


def resume(nom, sejours):
    if not sejours:
        print(f"   {nom} : 0 séjour")
        return
    prix = sorted(p for p in sejours.values() if p)
    print(f"   {nom} : {len(sejours)} séjours distincts, de {prix[0]} $ à {prix[-1]} $")


def main():
    token = os.environ.get("TRAVELPAYOUTS_TOKEN", "").strip()
    if not token:
        print("Jeton absent.")
        sys.exit(1)
    for origine, dest in ROUTES:
        print(f"\n=== {origine} -> {dest} ===")
        resume("A (jour par jour, janvier)", methode_a(token, origine, dest))
        resume("B (calendrier, janv. à mars)", methode_b(token, origine, dest, True))


if __name__ == "__main__":
    main()
