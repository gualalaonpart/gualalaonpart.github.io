"""Détection des aubaines.

Lit data/memoire-prix.json (historique des prix repérés chaque jour) et cherche les
routes dont le prix du jour est nettement sous la normale de cette route.

Règle : il faut au moins MIN_JOURS jours d'historique pour une route, sinon
le programme reste silencieux pour cette route.
Résultat : data/memoire-aubaines.json et data/apercu-du-jour.md
"""
import json
import os
import statistics
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date
from pathlib import Path

from aeroports import LOINTAINES, VILLE_DE
from liens import lien_google_flights

MIN_JOURS = 14      # jours d'historique requis par route
BAISSE_MIN = 0.20   # 20 % sous la médiane de la route
PRIX_MIN = 50       # ignore les prix invraisemblables (en CAD)
NB_TOP = 10         # nombre d'aubaines montrées chaque matin (le choix se fait ensuite, à la main)

RACINE = Path(__file__).resolve().parent.parent
FICHIER_PRIX = RACINE / "data" / "memoire-prix.json"
ANCIEN_PRIX = RACINE / "data" / "prices.json"
SORTIE_JSON = RACINE / "data" / "memoire-aubaines.json"
SORTIE_MD = RACINE / "data" / "apercu-du-jour.md"
MEMOIRE_GOOGLE = RACINE / "data" / "memoire-google.json"   # prix des aubaines de Google, notés chaque jour (pas encore utilisés)


def aubaines_google(cle):
    """Aubaines affichées par Google Flights (via SerpApi) pour nos 3 aéroports de départ.
    Une seule demande par jour (1 recherche du forfait gratuit de 250 par mois)."""
    params = urllib.parse.urlencode({
        "engine": "google_flights_deals", "departure_id": "YUL,YQB,YOW", "currency": "CAD",
        "gl": "ca", "hl": "fr", "type": 1, "trip_length": "7,21", "api_key": cle})
    with urllib.request.urlopen(f"https://serpapi.com/search.json?{params}", timeout=90) as r:
        return json.loads(r.read().decode("utf-8")).get("deals") or []


VILLES_DEPART = {"YUL": "Montréal", "YQB": "Québec", "YOW": "Gatineau-Ottawa"}
NOMS_VILLES = {"TFS": "Tenerife", "MCO": "Orlando"}  # codes absents de la liste publique


def charger_noms_villes():
    """Noms des villes (données publiques de Travelpayouts, sans clé) : français d'abord,
    puis anglais pour les codes qui n'ont pas de nom français. Sinon, on garde les codes."""
    for langue in ("fr", "en"):
        try:
            with urllib.request.urlopen(f"https://api.travelpayouts.com/data/{langue}/cities.json", timeout=30) as r:
                for v in json.loads(r.read().decode("utf-8")):
                    nom = v.get("name") or (v.get("name_translations") or {}).get("en")
                    if v.get("code") and nom and v["code"] not in NOMS_VILLES:
                        NOMS_VILLES[v["code"]] = nom
        except Exception as err:  # noqa: BLE001
            print(f"Noms des villes ({langue}) indisponibles ({type(err).__name__}).")


def trajet(c):
    """« Montréal → Medellín (MDE) » (ou les codes si le nom est inconnu)."""
    o = VILLES_DEPART.get(c["origine"], c["origine"])
    d = c["destination"]
    nom = NOMS_VILLES.get(d)
    return f"{o} → {nom} ({d})" if nom else f"{o} → {d}"


def px(n):
    """1500 -> « 1 500 $ » (espace insécable, comme au Québec)."""
    return f"{int(round(float(n))):,}".replace(",", "\u00a0") + "\u00a0$"


MOIS_COURT = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]


def dates_fr(depart, retour):
    """« 2027-03-26 », « 2027-04-04 » -> « 26 mars au 4 avr. 2027 » (l'année une seule fois si elle est la même)."""
    try:
        a, b = date.fromisoformat(depart), date.fromisoformat(retour)
    except (TypeError, ValueError):
        return "à confirmer"
    court = lambda x: f"{'1er' if x.day == 1 else x.day}\u00a0{MOIS_COURT[x.month - 1]}"
    if a.year == b.year:
        return f"{court(a)} au {court(b)} {b.year}"
    return f"{court(a)} {a.year} au {court(b)} {b.year}"


def prix_courant(c):
    """Prix courant : 75e centile de notre historique (médiane si absent)."""
    return c.get("fourchette_haute") or c["mediane"]


def pct_courant(c):
    """Rabais sous le prix courant (75e centile de notre historique), pour l'aperçu."""
    ref = prix_courant(c)
    return f"-{max(0, round((1 - c['prix'] / ref) * 100))} %"


def jour(entree):
    return str(entree.get("checked", ""))[:10]


def main():
    if not FICHIER_PRIX.exists() and ANCIEN_PRIX.exists():
        ANCIEN_PRIX.rename(FICHIER_PRIX)
    if not FICHIER_PRIX.exists():
        print("Aucun fichier de prix.")
        return
    donnees = json.loads(FICHIER_PRIX.read_text(encoding="utf-8"))
    donnees = [d for d in donnees
               if d.get("price") and d["price"] >= PRIX_MIN and jour(d)]
    if not donnees:
        print("Aucune donnée utilisable.")
        return

    jours_tous = sorted({jour(d) for d in donnees})
    aujourdhui = jours_tous[-1]

    # Meilleur prix de chaque jour, pour chaque route
    par_route = defaultdict(dict)  # (origine, dest) -> {jour: entree}
    for d in donnees:
        cle = (d["origin"], d["destination"])
        j = jour(d)
        if j not in par_route[cle] or d["price"] < par_route[cle][j]["price"]:
            par_route[cle][j] = d

    candidats = []
    sous_seuil = []  # juste sous le seuil : montrées aussi (« À regarder aussi »), et choisissables
    toutes = []  # (baisse, route, prix, médiane) pour l'aperçu des plus proches
    routes_pretes = 0
    for (origine, dest), jours in par_route.items():
        if aujourdhui not in jours:
            continue
        historique = [e["price"] for j, e in jours.items() if j < aujourdhui]
        if len(historique) < MIN_JOURS:
            continue
        routes_pretes += 1
        mediane = statistics.median(historique)
        actuel = jours[aujourdhui]
        baisse = 1 - actuel["price"] / mediane
        toutes.append((baisse, f"{origine} → {dest}", actuel["price"], round(mediane)))
        # Fourchette habituelle : du 25e au 75e centile (on ignore les extrêmes)
        fourchette = statistics.quantiles(historique, n=4)
        c = {
            "origine": origine,
            "destination": dest,
            "prix": actuel["price"],
            "mediane": round(mediane),
            "baisse_pct": round(baisse * 100),
            "plus_bas_jamais_vu": actuel["price"] <= min(historique),
            "plus_bas_historique": min(historique),
            "fourchette_basse": round(fourchette[0]),
            "fourchette_haute": round(fourchette[2]),
            "historique_depuis": min(j for j in jours if j < aujourdhui),
            "depart": (actuel.get("departure_at") or "")[:10],
            "retour": (actuel.get("return_at") or "")[:10],
            "escales": actuel.get("transfers"),
            "compagnie": actuel.get("airline"),
            "jours_historique": len(historique),
            "source": "Travelpayouts",
        }
        (candidats if baisse >= BAISSE_MIN else sous_seuil).append(c)

    # Deuxième source : les aubaines de Google Flights, comparées à la normale de NOTRE historique
    cle = os.environ.get("SERPAPI_KEY", "").strip()
    if cle:
        try:
            deals = aubaines_google(cle)
        except Exception as err:
            print(f"Google Flights (SerpApi) indisponible : {type(err).__name__}")
            deals = []
        print(f"Google Flights : {len(deals)} aubaines reçues")
        if deals:   # on garde une trace de chaque jour, pour l'analyser plus tard
            try:
                ancien = json.loads(MEMOIRE_GOOGLE.read_text(encoding="utf-8")) if MEMOIRE_GOOGLE.exists() else []
            except json.JSONDecodeError:
                ancien = []
            ancien = [x for x in ancien if x.get("checked") != aujourdhui]
            ancien += [{"checked": aujourdhui, "origin": d.get("departure_airport_code"),
                        "destination": d.get("arrival_airport_code"), "price": d.get("price"),
                        "departure_at": d.get("outbound_date"), "return_at": d.get("return_date"),
                        "transfers": d.get("stops"), "airline": d.get("airline_code") or d.get("airline")}
                       for d in deals]
            MEMOIRE_GOOGLE.write_text(json.dumps(ancien, ensure_ascii=False), encoding="utf-8")
        deja = {(c["origine"], c["destination"]) for c in candidats}
        for dl in deals:
            origine, dest, prix = dl.get("departure_airport_code"), dl.get("arrival_airport_code"), dl.get("price")
            dest = dest if (origine, dest) in par_route else VILLE_DE.get(dest, dest)
            jours = par_route.get((origine, dest))
            if not (jours and prix and prix >= PRIX_MIN) or (origine, dest) in deja:
                continue
            historique = [e["price"] for j, e in jours.items() if j < aujourdhui]
            if len(historique) < MIN_JOURS:
                continue
            mediane = statistics.median(historique)
            baisse = 1 - prix / mediane
            toutes.append((baisse, f"{origine} → {dest}", prix, round(mediane)))
            fourchette = statistics.quantiles(historique, n=4)
            c = {
                "origine": origine, "destination": dest, "prix": prix,
                "mediane": round(mediane), "baisse_pct": round(baisse * 100),
                "plus_bas_jamais_vu": prix <= min(historique),
                "plus_bas_historique": min(historique),
                "fourchette_basse": round(fourchette[0]), "fourchette_haute": round(fourchette[2]),
                "historique_depuis": min(j for j in jours if j < aujourdhui),
                "depart": (dl.get("outbound_date") or "")[:10], "retour": (dl.get("return_date") or "")[:10],
                "escales": dl.get("stops"), "compagnie": dl.get("airline_code") or dl.get("airline"),
                "jours_historique": len(historique), "source": "Google Flights",
            }
            (candidats if baisse >= BAISSE_MIN else sous_seuil).append(c)
    # Classement : le rabais compte d'abord. Un vol avec 2 escales ou plus perd 5 points par escale
    # au-delà de la première : il passe devant seulement si son rabais est nettement meilleur.
    # Pour les destinations lointaines (Asie, Océanie, Afrique...), 2 escales sont normales :
    # la pénalité commence à la 3e escale.
    def score(c):
        e = c.get("escales")
        e = e if isinstance(e, int) else 0
        gratuites = 2 if c["destination"] in LOINTAINES else 1
        return c["baisse_pct"] - 5 * max(0, e - gratuites)
    candidats.sort(key=score, reverse=True)
    charger_noms_villes()
    total_candidats = len(candidats)
    candidats = candidats[:NB_TOP]
    deja_vues = {(c["origine"], c["destination"]) for c in candidats}
    sous_seuil = [c for c in sorted(sous_seuil, key=lambda c: c["baisse_pct"], reverse=True)
                  if (c["origine"], c["destination"]) not in deja_vues][:5]
    for i, c in enumerate(candidats + sous_seuil, 1):
        c["numero"] = i
        c["id"] = f"{c['origine']}-{c['destination']}-{aujourdhui}".lower()
        c["lien_google"] = (lien_google_flights(c["origine"], c["destination"], c["depart"], c["retour"])
                            if c.get("depart") and c.get("retour") else "")

    SORTIE_JSON.write_text(
        json.dumps({"jour": aujourdhui, "candidats": candidats, "autres": sous_seuil},
                   ensure_ascii=False, indent=2), encoding="utf-8")

    lignes = [f"# Aperçu des aubaines : {aujourdhui}", ""]
    if routes_pretes == 0:
        max_jours = max((len([j for j in v if j < aujourdhui])
                         for v in par_route.values()), default=0)
        lignes += [
            f"Historique insuffisant : {max_jours} jour(s) sur {MIN_JOURS} requis.",
            "Le programme reste silencieux. Aucune aubaine à vérifier.",
        ]
    elif not candidats:
        lignes += [f"{routes_pretes} routes analysées. Aucune aubaine aujourd'hui "
                   f"(seuil : {round(BAISSE_MIN * 100)} %).", "",
                   "Les plus proches :", "",
                   "| Route | Prix | Normale | Baisse |", "|:-:|:-:|:-:|:-:|"]
        for b, route, prix, med in sorted(toutes, reverse=True)[:5]:
            lignes.append(f"| {route} | {px(prix)} | {px(med)} | -{round(b * 100)} % |")
    else:
        lignes += [
            f"{total_candidats} aubaine(s) possible(s) sur {routes_pretes} routes analysées. Voici les {len(candidats)} meilleures.",
            "**Étape 1 : clique sur « Vérifier » pour voir le vrai prix dans Google Flights (gratuit).**",
            "**Étape 2 : dis-moi les numéros que tu prends** (ex. « je prends la 3 et la 10 »). Chaque aubaine choisie coûte environ 8 jetons.",
            "",
            "| # | Trajet | Prix | Normale<br>(médiane) | Baisse | Sous le prix courant<br>(75e centile) | Prix courant<br>(75e centile) | Dates | Escales | Source | Vérifier |",
            "|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|",
        ]
        for c in candidats:
            note = " ⭐" if c["plus_bas_jamais_vu"] else ""
            verif = f"[Google Flights]({c['lien_google']})" if c["lien_google"] else ""
            lignes.append(
                f"| {c['numero']} | {trajet(c)} | {px(c['prix'])} | "
                f"{px(c['mediane'])} | -{c['baisse_pct']} %{note} | {pct_courant(c)} | {px(prix_courant(c))} | "
                f"{dates_fr(c['depart'], c['retour'])} | {c['escales']} | {c.get('source', 'Travelpayouts')} | {verif} |")
        lignes += ["", "⭐ = plus bas prix de tout l'historique de cette route.",
                   "« Baisse » (sous la médiane) sert à trouver les aubaines. « Sous le prix courant » (75e centile de notre historique) est le rabais que la fiche affichera ; avec l'historique de Google, il sera calculé de nouveau.",
                   "Les prix de Travelpayouts viennent d'une mémoire un peu ancienne : celui de Google Flights fait foi."]
        if sous_seuil:
            lignes += ["", "À regarder aussi (juste sous le seuil de 20 %, tu peux aussi les choisir) :", "",
                       "| # | Trajet | Prix | Normale<br>(médiane) | Baisse | Dates | Escales | Vérifier |",
                       "|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|"]
            for c in sous_seuil:
                verif = f"[Google Flights]({c['lien_google']})" if c["lien_google"] else ""
                lignes.append(f"| {c['numero']} | {trajet(c)} | {px(c['prix'])} | "
                              f"{px(c['mediane'])} | -{c['baisse_pct']} % | {dates_fr(c['depart'], c['retour'])} | "
                              f"{c['escales']} | {verif} |")
    SORTIE_MD.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print("\n".join(lignes))
    import jetons  # met à jour le compteur de jetons (ne plante jamais)
    jetons.mettre_a_jour()


if __name__ == "__main__":
    main()
