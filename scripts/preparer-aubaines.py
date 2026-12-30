"""Préparation des aubaines du jour (les 3 meilleures).

Pour chaque aubaine possible trouvée par reperer-aubaines.py (data/memoire-aubaines.json),
cherche plusieurs séjours de cette route (prochains mois), garde ceux dont le
prix est nettement sous la normale, et écrit un fichier "à vérifier"
("verifie": false) dans data/fiches-kit/<id>.json. Ensuite, generer-fiches.py en
fait une fiche prête à coller dans Kit (avec un avertissement tant que le prix
n'est pas vérifié).

Rien n'est publié : l'aubaine doit être vérifiée dans Google Flights, puis
complétée (texte, photo, "verifie": true). Un fichier déjà présent n'est jamais
écrasé. Les prix viennent du cache de Travelpayouts : ils ne sont pas garantis.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from aeroports import AEROPORTS
from pathlib import Path

URL = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"
RACINE = Path(__file__).resolve().parent.parent
FICHIER_CANDIDATS = RACINE / "data" / "memoire-aubaines.json"
DOSSIER_AUBAINES = RACINE / "data" / "fiches-kit"

MOIS_A_CHERCHER = 9        # nombre de mois de départ à explorer
DUREE_MIN, DUREE_MAX = 7, 30   # durée des séjours gardés (jours)
SEUIL_SOUS_NORMALE = 0.15  # un séjour est gardé s'il est 15 % sous la normale
MAX_SEJOURS = 200
MAX_PAR_MOIS = 200         # pour varier les mois de départ (avril ET mai, par exemple)
MAX_BROUILLONS = 5         # nombre de brouillons préparés par jour (les plus gros rabais)
GARDER_JOURS = 14          # les aubaines NON vérifiées plus vieilles sont effacées
PAUSE = 0.5

VILLES = {"YUL": "Montréal", "YQB": "Québec", "YOW": "Gatineau-Ottawa"}
COMPAGNIES = {"AC": "Air Canada", "TS": "Air Transat", "WS": "WestJet",
              "F8": "Flair Airlines", "AF": "Air France", "BA": "British Airways",
              "LH": "Lufthansa", "KL": "KLM", "TP": "TAP Air Portugal",
              "IB": "Iberia", "UX": "Air Europa", "EI": "Aer Lingus",
              "TK": "Turkish Airlines", "EK": "Emirates", "QR": "Qatar Airways",
              "DL": "Delta", "UA": "United", "AA": "American Airlines",
              "AM": "Aeromexico", "PD": "Porter Airlines", "SQ": "Singapore Airlines"}


def charger_noms(token):
    """Noms des villes et pays en français (données publiques de Travelpayouts).
    En cas de problème, on laisse [à remplir] : le brouillon ne sera pas publié."""
    villes, pays = {}, {}
    try:
        base = "https://api.travelpayouts.com/data/fr/"
        with urllib.request.urlopen(base + "countries.json", timeout=30) as r:
            pays = {p["code"]: p["name"] for p in json.loads(r.read().decode())}
        with urllib.request.urlopen(base + "cities.json", timeout=30) as r:
            for v in json.loads(r.read().decode()):
                villes[v["code"]] = (v["name"], v.get("country_code"))
    except Exception as err:  # noqa: BLE001
        print(f"Noms des villes indisponibles ({err}) : à remplir à la main.")
    return villes, pays


def fetch_mois(token, origine, destination, mois):
    params = urllib.parse.urlencode({
        "origin": origine, "destination": destination, "one_way": "false",
        "currency": "cad", "sorting": "price", "limit": 100,
        "departure_at": mois,
    })
    requete = urllib.request.Request(
        f"{URL}?{params}", headers={"X-Access-Token": token})
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        return json.loads(reponse.read().decode("utf-8")).get("data", [])


def filtre_escales(escales):
    """Google : 1 = sans escale seulement, 2 = 1 escale ou moins, 3 = 2 escales ou moins.
    Ainsi, jamais plus d'escales que l'aubaine repérée."""
    code = {0: 1, 1: 2, 2: 3}.get(escales)
    return {"stops": code} if code else {}


def fetch_calendrier_google(cle, origine, dest, duree, escales=None):
    """Prix par date de départ (séjour de `duree` jours) selon Google Flights, via SerpApi.
    Une demande = une recherche du forfait gratuit (250 par mois)."""
    params = urllib.parse.urlencode({
        "engine": "google_flights_calendar", "departure_id": origine, "arrival_id": AEROPORTS.get(dest, dest),
        "date_range_start": date.today().isoformat(),
        "date_range_end": (date.today() + timedelta(days=199)).isoformat(),
        "round_trip_days": duree, "type": 1, "currency": "CAD", "gl": "ca", "hl": "fr",
        "api_key": cle, **filtre_escales(escales)})
    with urllib.request.urlopen(f"https://serpapi.com/search.json?{params}", timeout=90) as r:
        return json.loads(r.read().decode("utf-8")).get("prices") or []


def mois_suivants(n, depuis=None):
    depuis = depuis or date.today()
    a, m = depuis.year, depuis.month
    for _ in range(n):
        yield f"{a:04d}-{m:02d}"
        m += 1
        if m == 13:
            a, m = a + 1, 1


def chercher_sejours(token, cand, vers_fetch=fetch_mois):
    origine, dest = cand["origine"], cand["destination"]
    limite = cand["mediane"] * (1 - SEUIL_SOUS_NORMALE)
    trouves = {}
    for mois in mois_suivants(MOIS_A_CHERCHER):
        try:
            offres = vers_fetch(token, origine, dest, mois)
        except urllib.error.HTTPError as err:
            print(f"Erreur HTTP {err.code} : {origine}-{dest} {mois}")
            offres = []
        prix_liste = sorted(o.get("price") for o in offres if o.get("price"))
        print(f"  {origine}-{dest} {mois} : {len(offres)} offres" + (f", de {prix_liste[0]} $ à {prix_liste[-1]} $ (limite {round(limite)} $)" if prix_liste else ""))
        for o in offres:
            dep, ret = (o.get("departure_at") or "")[:10], (o.get("return_at") or "")[:10]
            prix = o.get("price")
            if not (dep and ret and prix):
                continue
            duree = (date.fromisoformat(ret) - date.fromisoformat(dep)).days
            if date.fromisoformat(dep) < date.today():
                continue
            if not DUREE_MIN <= duree <= DUREE_MAX or prix > limite:
                continue
            cle = (dep, ret)
            if cle not in trouves or prix < trouves[cle]["prix"]:
                trouves[cle] = {"depart": dep, "retour": ret, "prix": prix,
                                "escales": o.get("transfers", 0),
                                "compagnie": o.get("airline", "")}
        time.sleep(PAUSE)
    # Le séjour de la détection est toujours inclus (il vient du même cache)
    if cand.get("depart") and cand.get("retour"):
        cle = (cand["depart"], cand["retour"])
        trouves.setdefault(cle, {"depart": cand["depart"], "retour": cand["retour"],
                                 "prix": cand["prix"], "escales": cand.get("escales", 0),
                                 "compagnie": cand.get("compagnie", "")})
    # Séjours de Google Flights (SerpApi) : beaucoup plus de dates que la mémoire gratuite
    cle = os.environ.get("SERPAPI_KEY", "").strip()
    if cle and cand.get("depart") and cand.get("retour"):
        duree = (date.fromisoformat(cand["retour"]) - date.fromisoformat(cand["depart"])).days
        duree = max(DUREE_MIN, min(DUREE_MAX, duree))
        try:
            lignes = fetch_calendrier_google(cle, origine, dest, duree, cand.get("escales"))
        except Exception as err:
            print(f"  Google Flights (SerpApi) indisponible : {type(err).__name__}")
            lignes = []
        print(f"  {origine}-{dest} Google Flights : {len(lignes)} dates, séjours de {duree} jours")
        for l in lignes:
            dep, ret, prix = l.get("outbound_date"), l.get("return_date"), l.get("price")
            if not (dep and ret and prix) or date.fromisoformat(dep) < date.today():
                continue
            if (dep, ret) == (cand["depart"], cand["retour"]):
                cand["prix_google_detection"] = prix   # Google confirme (ou non) le prix repéré
            if prix > limite:
                continue
            cle_s = (dep, ret)
            if cle_s in trouves:   # même séjour déjà connu : on garde ses détails (escales, compagnie)
                trouves[cle_s]["prix"] = min(trouves[cle_s]["prix"], prix)
            else:
                trouves[cle_s] = {"depart": dep, "retour": ret, "prix": prix,
                                  "escales": None, "compagnie": "", "source": "google"}
    sejours = sorted(trouves.values(), key=lambda s: (s["depart"], s["retour"]))
    if len(sejours) > MAX_SEJOURS:
        par_prix = sorted(sejours, key=lambda s: s["prix"])
        garder, compte = [], {}
        for s in par_prix:   # d'abord les moins chers de chaque mois de départ
            m = s["depart"][:7]
            if compte.get(m, 0) < MAX_PAR_MOIS and len(garder) < MAX_SEJOURS:
                garder.append(s); compte[m] = compte.get(m, 0) + 1
        for s in par_prix:   # puis on complète avec les moins chers qui restent
            if len(garder) >= MAX_SEJOURS:
                break
            if s not in garder:
                garder.append(s)
        sejours = sorted(garder, key=lambda s: (s["depart"], s["retour"]))
    return sejours


def brouillon(cand, sejours, jour, villes, pays):
    moins_cher = min(sejours, key=lambda s: s["prix"])
    nom_ville, code_pays = villes.get(cand["destination"], ("[à remplir]", None))
    nom_pays = pays.get(code_pays, "[à remplir]") if code_pays else "[à remplir]"
    code_cie = moins_cher.get("compagnie") or ""
    return {
        "origine": {"code": cand["origine"], "ville": VILLES.get(cand["origine"], cand["origine"])},
        "destination": {"code": cand["destination"], "ville": nom_ville, "pays": nom_pays},
        "prix": moins_cher["prix"],
        "prix_habituel": cand["mediane"],
        "rabais_pct": round((1 - moins_cher["prix"] / cand["mediane"]) * 100),
        "fourchette_basse": cand.get("fourchette_basse"),
        "fourchette_haute": cand.get("fourchette_haute"),
        "plus_bas_jamais_vu": bool(cand.get("plus_bas_historique") is not None
                                   and moins_cher["prix"] <= cand["plus_bas_historique"]),
        "suivi_depuis": cand.get("historique_depuis"),
        "compagnie": COMPAGNIES.get(code_cie, code_cie or ""),
        "escales": (cand.get("escales") if moins_cher.get("source") == "google" else moins_cher.get("escales", 0)),
        "escales_max": moins_cher.get("source") == "google",
        "prix_google_detection": cand.get("prix_google_detection"),
        "repere_le": jour,
        "description": "[À écrire]",
        "photo": "",
        "verifie": False,
        "sejours": [{k: s[k] for k in ("depart", "retour", "prix", "escales")} for s in sejours],
    }


def nettoyer_vieux_brouillons():
    """Efface les aubaines non vérifiées dont la date (dans le nom) a plus de GARDER_JOURS jours.
    Une aubaine vérifiée n'est jamais effacée."""
    if not DOSSIER_AUBAINES.exists():
        return
    for p in DOSSIER_AUBAINES.glob("*.json"):
        if p.name.startswith("_"):
            continue
        try:
            jour = date.fromisoformat(p.stem.replace("-verifie", "")[-10:])
            verifie = json.loads(p.read_text(encoding="utf-8")).get("verifie") is True
        except (ValueError, json.JSONDecodeError):
            continue
        if not verifie and (date.today() - jour).days > GARDER_JOURS:
            p.unlink()
            print(f"Ancienne aubaine non vérifiée effacée : {p.name}")


def main():
    token = os.environ.get("TRAVELPAYOUTS_TOKEN", "").strip()
    if not token:
        print("Jeton absent (TRAVELPAYOUTS_TOKEN).")
        sys.exit(1)
    if not FICHIER_CANDIDATS.exists():
        print("Aucun fichier de candidats.")
        return
    nettoyer_vieux_brouillons()
    data = json.loads(FICHIER_CANDIDATS.read_text(encoding="utf-8"))
    candidats = data.get("candidats", [])[:MAX_BROUILLONS]
    if not candidats:
        print("Aucune aubaine possible aujourd'hui : rien à préparer.")
        return
    villes, pays = charger_noms(token)
    DOSSIER_AUBAINES.mkdir(parents=True, exist_ok=True)
    for cand in candidats:
        nom = f"{cand['origine']}-{cand['destination']}-{data['jour']}".lower()
        if (DOSSIER_AUBAINES / f"{nom}.json").exists() or (DOSSIER_AUBAINES / f"{nom}-verifie.json").exists():
            print(f"{nom} : déjà présent, laissé tel quel.")
            continue
        sejours = chercher_sejours(token, cand)
        if not sejours:
            print(f"{cand['origine']}-{cand['destination']} : aucun séjour retenu.")
            continue
        b = brouillon(cand, sejours, data["jour"], villes, pays)
        (DOSSIER_AUBAINES / f"{nom}.json").write_text(
            json.dumps(b, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"À vérifier : data/fiches-kit/{nom}.json "
              f"({len(sejours)} séjours, dès {b['prix']} $, -{b['rabais_pct']} %)")


if __name__ == "__main__":
    main()
