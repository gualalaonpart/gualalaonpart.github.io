"""Détection des aubaines.

Lit data/memoire-prix.json (historique des prix repérés chaque jour) et cherche les
routes dont le prix du jour est nettement sous la normale de cette route.

Règle : il faut au moins MIN_JOURS jours d'historique pour une route, sinon
le programme reste silencieux pour cette route.
Résultat : data/memoire-aubaines.json et data/apercu-du-jour.md
"""
import json
import statistics
from collections import defaultdict
from pathlib import Path

MIN_JOURS = 14      # jours d'historique requis par route
BAISSE_MIN = 0.20   # 20 % sous la médiane de la route
PRIX_MIN = 50       # ignore les prix invraisemblables (en CAD)

RACINE = Path(__file__).resolve().parent.parent
FICHIER_PRIX = RACINE / "data" / "memoire-prix.json"
ANCIEN_PRIX = RACINE / "data" / "prices.json"
SORTIE_JSON = RACINE / "data" / "memoire-aubaines.json"
SORTIE_MD = RACINE / "data" / "apercu-du-jour.md"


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
        if baisse >= BAISSE_MIN:
            candidats.append({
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
            })
    candidats.sort(key=lambda c: c["baisse_pct"], reverse=True)

    SORTIE_JSON.write_text(
        json.dumps({"jour": aujourdhui, "candidats": candidats},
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
                   "| Route | Prix | Normale | Baisse |", "|---|---|---|---|"]
        for b, route, prix, med in sorted(toutes, reverse=True)[:5]:
            lignes.append(f"| {route} | ≈ {prix} $ | ≈ {med} $ | -{round(b * 100)} % |")
    else:
        lignes += [
            f"{len(candidats)} aubaine(s) possible(s) sur {routes_pretes} routes analysées.",
            "≈ = prix approximatif, repéré à un moment donné.",
            "**À vérifier à la main (Google Flights / ITA Matrix) avant d'envoyer.**",
            "",
            "| Route | Prix | Normale | Baisse | Dates | Escales | Cie |",
            "|---|---|---|---|---|---|---|",
        ]
        for c in candidats:
            note = " ⭐" if c["plus_bas_jamais_vu"] else ""
            lignes.append(
                f"| {c['origine']} → {c['destination']} | ≈ {c['prix']} $ | "
                f"≈ {c['mediane']} $ | -{c['baisse_pct']} %{note} | "
                f"{c['depart']} au {c['retour']} | {c['escales']} | {c['compagnie']} |")
        lignes += ["", "⭐ = plus bas prix de tout l'historique de cette route."]
        autres = [t for t in sorted(toutes, reverse=True) if t[0] < BAISSE_MIN][:3]
        if autres:
            lignes += ["", "Juste sous le seuil :", ""]
            lignes += [f"- {r} : ≈ {p} $ (normale ≈ {m} $), -{round(b * 100)} %" for b, r, p, m in autres]
    SORTIE_MD.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print("\n".join(lignes))


if __name__ == "__main__":
    main()
