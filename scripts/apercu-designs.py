"""Fabrique un aperçu de tous les designs (fiches et pages) avec les vraies données d'une aubaine.
Usage : python scripts/apercu-designs.py <fichier.json> <dossier de sortie>
Rien n'est publié : on écrit seulement dans le dossier de sortie."""
import importlib.util
import json
import shutil
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import designs  # noqa: E402

spec = importlib.util.spec_from_file_location("gf", ICI / "generer-fiches.py")
gf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gf)


def resume_mois(sejours):
    cles = sorted(gf.regrouper_par_mois(sejours))
    n = len(sejours)
    mots = "séjour" if n == 1 else "séjours"
    annees = sorted({a for a, _ in cles})
    noms = [gf.MOIS[m - 1] for _, m in cles]
    noms[0] = noms[0].capitalize()
    if len(annees) == 1:
        return f"{', '.join(noms)} {annees[0]} ({n} {mots})"
    return f"{', '.join(f'{gf.MOIS[m-1]} {a}' for a, m in cles).capitalize()} ({n} {mots})"


def contexte(a, photo_courriel, photo_page):
    o, dest = a["origine"], a["destination"]
    esc = gf.escales_aubaine(a)
    cie = gf.compagnie_connue(a)
    mois = []
    for (annee, m), lst in sorted(gf.regrouper_par_mois(a["sejours"]).items()):
        items = []
        for s in sorted(lst, key=lambda s: s["depart"]):
            duree = (gf.d(s["retour"]) - gf.d(s["depart"])).days
            items.append({
                "prix_n": s["prix"], "prix": gf.px(s["prix"]), "duree": duree,
                "dates": f'{gf.e(gf.date_courte(s["depart"]))} au {gf.e(gf.date_courte(s["retour"]))}',
                "dates_courtes": f'{gf.e(gf.date_courte(s["depart"]))} → {gf.e(gf.date_courte(s["retour"]))}',
                "esc": (gf.SEP + gf.e(gf.texte_escales(s.get("escales")))) if s.get("escales") is not None else "",
                "lien": gf.e(gf.lien_google_flights(o["code"], dest["code"], s["depart"], s["retour"])),
            })
        mois.append({"court": gf.MOIS[m - 1].capitalize()[:4] if len(gf.MOIS[m - 1]) > 5 else gf.MOIS[m - 1].capitalize(),
                     "long": f"{gf.MOIS[m - 1]} {annee}", "n": len(lst), "items": items,
                     "mini": min(s["prix_n"] for s in items)})
    n = len(a["sejours"])
    return {
        "id": a["id"], "url": gf.e(f"{gf.SITE}/aubaines/{a['id']}.html"), "site": gf.SITE,
        "photo_url": photo_courriel, "photo_page": photo_page,
        "o_code": gf.e(o["code"]), "o_ville": gf.e(o["ville"]),
        "d_code": gf.e(dest["code"]), "d_ville": gf.e(dest["ville"]), "d_pays": gf.e(dest["pays"]),
        "prix": gf.px(a["prix"]), "rabais": gf.e(a.get("rabais_pct", 0)),
        "rabais_txt": gf.e(gf.texte_rabais(a)),
        "repere": gf.e(gf.date_longue(a["repere_le"])), "repere_iso": gf.e(a["repere_le"]),
        "repere_num": gf.e(a["repere_le"]),
        "dates": gf.e(resume_mois(a["sejours"])),
        "escales": gf.e(esc), "escales_court": gf.e(esc or "À confirmer"),
        "cie_esc": gf.e(cie + (f" ({esc.lower()})" if esc else "")) if cie else gf.e(esc),
        "desc": gf.e(a.get("description", "")), "n": n,
        "nb_sejours": f"{n} séjour{'s' if n > 1 else ''} repéré{'s' if n > 1 else ''}.",
        "titre": gf.e(f'{o["ville"]} → {dest["ville"]}'), "mois": mois,
        "gf_autres": f'https://www.google.com/travel/flights?q=Flights%20from%20{gf.e(o["code"])}%20to%20{gf.e(dest["code"])}&curr=CAD&hl=fr',
    }


def main():
    src, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    a = json.loads(src.read_text(encoding="utf-8"))
    a["id"] = "exemple"
    a["sejours"] = gf.sejours_proches(a["sejours"])
    sortie.mkdir(parents=True, exist_ok=True)
    (sortie / "aubaines").mkdir(exist_ok=True)
    shutil.copy(gf.RACINE / "remplacement.jpg", sortie / "remplacement.jpg")
    shutil.copy(gf.RACINE / "om.jpg", sortie / "om.jpg")
    cf = contexte(a, "remplacement.jpg", "../remplacement.jpg")
    fond = '<!DOCTYPE html><html lang="fr"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fiche {}</title></head><body style="margin:0;padding:16px;background:#f4efe6">{}</body></html>'
    for k, f in designs.COURRIELS.items():
        (sortie / f"fiche-{k}.html").write_text(fond.format(k, f(cf)), encoding="utf-8")
    for k, f in designs.PAGES.items():
        (sortie / "aubaines" / f"page-{k}.html").write_text(f(cf), encoding="utf-8")
    # versions actuelles pour comparer
    a2 = dict(a)
    (sortie / "fiche-actuelle.html").write_text(
        fond.format("actuelle", gf.courriel_html(a2).replace("remplacement.jpg", "")), encoding="utf-8")
    (sortie / "aubaines" / "page-actuelle.html").write_text(gf.page_html(a2), encoding="utf-8")
    print("OK", sortie)


main()
