"""Prépare les aubaines CHOISIES à la main parmi le top 10 du matin.

Usage : python scripts/choisir-aubaines.py "3,10"      (numéros de data/apercu-du-jour.md)

Pour chaque numéro :
  1) séjours du cache gratuit de Travelpayouts (aucun jeton)
  2) séjours de Google Flights, 7 durées : 7, 10, 14, 18, 22, 26, 30 jours (+ la durée de l'aubaine
     si elle n'y est pas) = 7 à 8 jetons SerpApi
  3) historique de prix de Google Flights pour cette route (1 jeton) : le « prix courant » est le
     75e centile de cet historique (sinon, le 75e centile de NOTRE historique, depuis le 15 déc. 2026)
Écrit data/fiches-kit/<id>.json (« verifie »: false). Une aubaine déjà vérifiée n'est jamais touchée.
La clé SerpApi n'est jamais affichée.
"""
import importlib.util
import json
import os
import re
import statistics
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aeroports import AEROPORTS  # noqa: E402

RACINE = Path(__file__).resolve().parent.parent
CANDIDATS = RACINE / "data" / "memoire-aubaines.json"
DOSSIER = RACINE / "data" / "fiches-kit"
DUREES = [7, 10, 14, 18, 22, 26, 30]

spec = importlib.util.spec_from_file_location("prep", Path(__file__).with_name("preparer-aubaines.py"))
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)


def prix_courant_google(cle, origine, dest, depart, retour):
    """75e centile de l'historique de Google Flights pour ces dates (1 jeton). None si absent."""
    params = urllib.parse.urlencode({
        "engine": "google_flights", "departure_id": origine,
        "arrival_id": AEROPORTS.get(dest, dest).split(",")[0],
        "outbound_date": depart, "return_date": retour, "currency": "CAD",
        "hl": "fr", "gl": "ca", "type": "1", "api_key": cle})
    try:
        with urllib.request.urlopen("https://serpapi.com/search.json?" + params, timeout=90) as r:
            ins = json.loads(r.read().decode("utf-8")).get("price_insights") or {}
    except Exception as err:  # jamais de texte d'erreur complet : il pourrait contenir la clé
        print(f"  Historique Google indisponible ({type(err).__name__}).")
        return None
    prix = [p[1] for p in (ins.get("price_history") or []) if len(p) == 2 and p[1]]
    if len(prix) < 10:
        return None
    return round(statistics.quantiles(prix, n=4)[2])


def meilleurs_mois(sejours, garder_mois):
    par_mois = {}
    for s in sejours:
        par_mois.setdefault(s["depart"][:7], []).append(s)
    classes = sorted(par_mois, key=lambda m: min(s["prix"] for s in par_mois[m]))
    mois = set(classes[:prep.MAX_MOIS]) | set(garder_mois)
    return [s for s in sejours if s["depart"][:7] in mois]


def preparer(cand, jour, token, cle, villes, pays):
    origine, dest = cand["origine"], cand["destination"]
    limite = cand["mediane"] * (1 - prep.SEUIL_SOUS_NORMALE)
    trouves = {(s["depart"], s["retour"]): s for s in prep.chercher_sejours(token, cand, avec_google=False)}
    durees = list(DUREES)
    if cand.get("depart") and cand.get("retour"):
        d = (date.fromisoformat(cand["retour"]) - date.fromisoformat(cand["depart"])).days
        d = max(prep.DUREE_MIN, min(prep.DUREE_MAX, d))
        if d not in durees:
            durees.append(d)
    for duree in durees:
        try:
            lignes = prep.fetch_calendrier_google(cle, origine, dest, duree, cand.get("escales"))
        except Exception as err:
            print(f"  {duree} jours : indisponible ({type(err).__name__})")
            continue
        n = 0
        for l in lignes:
            dep, ret, prix = l.get("outbound_date"), l.get("return_date"), l.get("price")
            if not (dep and ret and prix) or date.fromisoformat(dep) < date.today():
                continue
            if (dep, ret) == (cand.get("depart"), cand.get("retour")):
                cand["prix_google_detection"] = prix
            if prix > limite:
                continue
            if (dep, ret) in trouves:
                trouves[(dep, ret)]["prix"] = min(trouves[(dep, ret)]["prix"], prix)
            else:
                trouves[(dep, ret)] = {"depart": dep, "retour": ret, "prix": prix,
                                       "escales": None, "compagnie": "", "source": "google"}
                n += 1
        print(f"  {duree} jours : {len(lignes)} dates, {n} séjours ajoutés")
    if not trouves:
        print(f"{cand['id']} : aucun séjour sous la normale, rien écrit.")
        return None
    tous = sorted(trouves.values(), key=lambda s: (s["depart"], s["retour"]))
    moins_cher = min(tous, key=lambda s: s["prix"])
    sejours = meilleurs_mois(tous, {moins_cher["depart"][:7]})
    b = prep.brouillon(cand, sejours, jour, villes, pays)
    # Prix courant : 75e centile de l'historique de Google, sinon de notre historique
    google = prix_courant_google(cle, origine, dest, moins_cher["depart"], moins_cher["retour"])
    if google:
        b["prix_courant"], b["prix_courant_source"] = google, "historique Google Flights (environ 60 jours)"
    else:
        b["prix_courant"] = cand.get("fourchette_haute") or cand["mediane"]
        b["prix_courant_source"] = "notre historique depuis le 15 décembre 2026"
    b["rabais_pct"] = max(0, round((1 - b["prix"] / b["prix_courant"]) * 100))
    return b


def main():
    token = os.environ.get("TRAVELPAYOUTS_TOKEN", "").strip()
    cle = os.environ.get("SERPAPI_KEY", "").strip()
    if not token or not cle:
        sys.exit("TRAVELPAYOUTS_TOKEN ou SERPAPI_KEY absent.")
    numeros = [int(x) for x in re.split(r"[,\s]+", (sys.argv[1] if len(sys.argv) > 1 else "").strip()) if x.isdigit()]
    if not numeros:
        sys.exit('Donne des numéros, par exemple : "3,10".')
    data = json.loads(CANDIDATS.read_text(encoding="utf-8"))
    villes, pays = prep.charger_noms(token)
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for n in numeros:
        cand = next((c for c in data["candidats"] + data.get("autres", []) if c.get("numero") == n), None)
        if not cand:
            print(f"Numéro {n} : introuvable dans l'aperçu du jour.")
            continue
        if (DOSSIER / f"{cand['id']}-verifie.json").exists():
            print(f"{cand['id']} : déjà vérifiée, laissée telle quelle.")
            continue
        print(f"Numéro {n} : {cand['origine']} → {cand['destination']}")
        b = preparer(cand, data["jour"], token, cle, villes, pays)
        if b:
            (DOSSIER / f"{cand['id']}.json").write_text(json.dumps(b, ensure_ascii=False, indent=2), encoding="utf-8")
            print(f"À vérifier : {cand['id']} ({len(b['sejours'])} séjours, dès {b['prix']} $, "
                  f"-{b['rabais_pct']} % sous {b['prix_courant']} $)")


if __name__ == "__main__":
    main()
    import jetons
    jetons.mettre_a_jour()
