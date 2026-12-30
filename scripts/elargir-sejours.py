"""Élargit les séjours d'UNE aubaine choisie : 7, 10, 14, 18, 22, 26 et 30 jours (Google Flights via SerpApi).

Usage : python scripts/elargir-sejours.py <id>      (ex. yul-las-2026-12-29)
Coût : jusqu'à 8 recherches SerpApi (une par durée). À lancer seulement pour l'aubaine qu'on envoie.
Ne garde que les séjours sous la normale (15 %), jamais plus d'escales que l'aubaine,
et les 4 meilleurs mois de départ.
"""
import importlib.util
import json
import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
RACINE = Path(__file__).resolve().parent.parent
DOSSIER = RACINE / "data" / "fiches-kit"
DUREES = [7, 10, 14, 18, 22, 26, 30]

spec = importlib.util.spec_from_file_location("prep", Path(__file__).with_name("preparer-aubaines.py"))
prep = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prep)


def trouver(id_):
    for nom in (f"{id_}-verifie.json", f"{id_}.json"):
        if (DOSSIER / nom).exists():
            return DOSSIER / nom
    sys.exit(f"Aubaine introuvable : {id_}")


def meilleurs_mois(sejours, garder_mois):
    par_mois = {}
    for s in sejours:
        par_mois.setdefault(s["depart"][:7], []).append(s)
    classes = sorted(par_mois, key=lambda m: min(s["prix"] for s in par_mois[m]))
    mois = set(classes[:prep.MAX_MOIS]) | set(garder_mois)
    return [s for s in sejours if s["depart"][:7] in mois]


def main():
    cle = os.environ.get("SERPAPI_KEY", "").strip()
    if not cle:
        sys.exit("Clé SERPAPI_KEY absente.")
    chemin = trouver(sys.argv[1])
    a = json.loads(chemin.read_text(encoding="utf-8"))
    origine, dest = a["origine"]["code"], a["destination"]["code"]
    limite = a["prix_habituel"] * (1 - prep.SEUIL_SOUS_NORMALE)
    escales = a.get("escales")
    durees = list(DUREES)
    for s in a["sejours"]:
        d = (date.fromisoformat(s["retour"]) - date.fromisoformat(s["depart"])).days
        if prep.DUREE_MIN <= d <= prep.DUREE_MAX and d not in durees and s.get("escales") is not None:
            durees.append(d)   # la durée de l'aubaine repérée
    trouves = {(s["depart"], s["retour"]): s for s in a["sejours"]}
    for duree in durees:
        try:
            lignes = prep.fetch_calendrier_google(cle, origine, dest, duree, escales)
        except Exception as err:
            print(f"  {duree} jours : indisponible ({type(err).__name__})")
            continue
        n = 0
        for l in lignes:
            dep, ret, prix = l.get("outbound_date"), l.get("return_date"), l.get("price")
            if not (dep and ret and prix) or date.fromisoformat(dep) < date.today() or prix > limite:
                continue
            if (dep, ret) in trouves:
                trouves[(dep, ret)]["prix"] = min(trouves[(dep, ret)]["prix"], prix)
            else:
                trouves[(dep, ret)] = {"depart": dep, "retour": ret, "prix": prix, "escales": None}
                n += 1
        print(f"  {duree} jours : {len(lignes)} dates, {n} séjours ajoutés")
    mois_aubaine = {s["depart"][:7] for s in a["sejours"] if s["prix"] == a["prix"]}
    sejours = meilleurs_mois(sorted(trouves.values(), key=lambda s: (s["depart"], s["retour"])), mois_aubaine)
    a["sejours"] = sejours
    a["prix"] = min(s["prix"] for s in sejours)
    a["rabais_pct"] = round((1 - a["prix"] / a["prix_habituel"]) * 100)
    chemin.write_text(json.dumps(a, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{chemin.name} : {len(sejours)} séjours, dès {a['prix']} $, -{a['rabais_pct']} %")


if __name__ == "__main__":
    main()
    import jetons
    jetons.mettre_a_jour()
