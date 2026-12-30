"""Génération des pages d'aubaines.

Lit chaque fichier data/fiches-kit/<id>.json (les fichiers dont le nom commence
par _ sont ignorés) et écrit :
  - aubaines/<id>.html : la page de détails (site GitHub Pages)
  - data/fiches-kit/<id>.html : le bloc HTML de la fiche, à coller dans Kit
Aucun prix n'est inventé : tout vient du fichier de l'aubaine.
"""
import base64
import html
import json
from datetime import date
from pathlib import Path
from urllib.parse import quote

RACINE = Path(__file__).resolve().parent.parent
DOSSIER_SOURCES = RACINE / "data" / "fiches-kit"
DOSSIER_PAGES = RACINE / "aubaines"
DOSSIER_COURRIELS = RACINE / "data" / "fiches-kit"
SITE = "https://gualalaonpart.github.io"
JOURS_AVANT_EXPIRATION = 3

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre"]
MOIS_COURT = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.",
              "août", "sept.", "oct.", "nov.", "déc."]


# Séparateur « · » avec un peu d'espace de chaque côté
SEP = "\u00a0\u00a0·\u00a0\u00a0"


def e(texte):
    return html.escape(str(texte), quote=True)


def fmt(n):
    """1508 -> « 1 508 » (espace insécable, comme au Québec)."""
    return f"{int(round(float(n))):,}".replace(",", "\u00a0")


def px(n):
    """Prix : « 1 508 $ » (espaces insécables)."""
    return f"{fmt(n)}\u00a0$"


def detail_prix(a):
    """Une seule ligne honnête sous le rabais : fourchette habituelle (du 25e au 75e
    centile des prix relevés) puis « plus bas prix relevé », seulement si c'est vrai."""
    phrases = []
    bas, haut = a.get("fourchette_basse"), a.get("fourchette_haute")
    if bas and haut:
        phrases.append(f"Habituellement entre {px(bas)} et {px(haut)} sur cette route.")
    if a.get("plus_bas_jamais_vu") and a.get("suivi_depuis"):
        d = date.fromisoformat(a["suivi_depuis"])
        phrases.append(f"Le plus bas prix relevé sur cette route depuis le {d.day} {MOIS[d.month - 1]} {d.year}.")
    return [" ".join(phrases)] if phrases else []


def d(iso):
    return date.fromisoformat(iso[:10])


def date_courte(iso):
    x = d(iso)
    return f"{x.day} {MOIS_COURT[x.month - 1]}"


def date_longue(iso):
    x = d(iso)
    mois = MOIS[x.month - 1]
    return f"{x.day} {mois} {x.year}" if x.day > 1 else f"1er {mois} {x.year}"


def compagnie_connue(a):
    c = str(a.get("compagnie", "") or "")
    return "" if ("confirmer" in c or "[" in c) else c


def escales_aubaine(a):
    """Escales de l'aubaine : « 2 escales ou moins » quand les séjours viennent de Google
    (le calendrier de Google filtre « au plus N escales »)."""
    n = a.get("escales")
    if n is None:
        return ""
    if a.get("escales_max") and n > 0:
        return f"{n} escale{'s' if n > 1 else ''} ou moins"
    return texte_escales(n)


def texte_escales(n):
    if n is None:
        return "Escales à confirmer"
    n = int(n or 0)
    return "Sans escale" if n == 0 else ("1 escale" if n == 1 else f"{n} escales")


# --- Lien Google Flights prérempli (aller-retour, 1 adulte, en CAD) ---
def _champ(tag, contenu):
    return bytes([tag, len(contenu)]) + contenu


def _etape(jour, depart, arrivee):
    ap = lambda c: _champ(0x12, c.encode())
    corps = (_champ(0x12, jour.encode()) + _champ(0x6A, ap(depart))
             + _champ(0x72, ap(arrivee)))
    return _champ(0x1A, corps)


def lien_google_flights(origine, destination, depart, retour):
    donnees = (_etape(depart, origine, destination)
               + _etape(retour, destination, origine)
               + bytes([0x40, 1, 0x48, 1, 0x98, 1, 1]))
    tfs = quote(base64.b64encode(donnees).decode(), safe="")
    return f"https://www.google.com/travel/flights?tfs={tfs}&hl=fr&curr=CAD"


def regrouper_par_mois(sejours):
    groupes = {}
    for s in sorted(sejours, key=lambda s: (s["depart"], s["retour"])):
        x = d(s["depart"])
        groupes.setdefault((x.year, x.month), []).append(s)
    return groupes


TOLERANCE_SEJOURS = 10  # on ne montre que les séjours à 10 $ ou moins du séjour le moins cher


def sejours_proches(sejours, tolerance=TOLERANCE_SEJOURS):
    """Garde seulement les séjours dont le prix est proche du plus bas (écart max : `tolerance` $)."""
    if not sejours:
        return sejours
    base = min(s["prix"] for s in sejours)
    return [s for s in sejours if s["prix"] <= base + tolerance]


def resume_dates(sejours):
    cles = sorted(regrouper_par_mois(sejours))
    n = len(sejours)
    mots = "séjour repéré" if n == 1 else "séjours repérés"
    (a1, m1), (a2, m2) = cles[0], cles[-1]
    if (a1, m1) == (a2, m2):
        periode = f"{MOIS[m1 - 1].capitalize()} {a1}"
    elif a1 == a2:
        periode = f"{MOIS[m1 - 1].capitalize()} à {MOIS[m2 - 1]} {a1}"
    else:
        periode = f"{MOIS[m1 - 1].capitalize()} {a1} à {MOIS[m2 - 1]} {a2}"
    return f"{periode} ({n} {mots})"


CSS_PAGE = """
html{background:#faf5eb}
body{font-family:"Instrument Sans",Arial,Helvetica,sans-serif;max-width:860px;margin:auto;padding:32px 24px 40px;background:#faf5eb;color:#2b2622;font-size:15px;line-height:1.45}
a{color:#2b2622}
.entete{text-align:center;margin-bottom:28px}
.photo{display:block;width:96px;height:96px;border-radius:50%;object-fit:cover;margin:0 auto 14px}
.marque{line-height:1.05;margin:0}
.gualala{display:block;font-family:"Archivo Black",Arial Black,Impact,sans-serif;font-weight:400;font-size:clamp(2.6rem,12vw,4rem);letter-spacing:1px}
.onpart{display:block;font-family:"Vollkorn",Georgia,serif;font-style:italic;font-size:clamp(1.2rem,5vw,1.6rem);letter-spacing:6px}
.marque a{text-decoration:none;color:inherit}
.vedette{display:flex;flex-wrap:wrap;gap:20px;margin-bottom:24px}
.image{flex:1 1 280px;min-height:200px;border-radius:10px;background:#ecdfc3;object-fit:cover;width:100%}
.infos{flex:1 1 320px;display:flex;flex-direction:column;justify-content:center;gap:8px}
h1{margin:0;font-family:"Archivo Black",Arial Black,sans-serif;font-weight:400;font-size:28px;line-height:1.15}
h2{margin:0 0 8px;font-family:"Archivo Black",Arial Black,sans-serif;font-weight:400;font-size:20px}
.prix{font-family:Georgia,'Times New Roman',serif;font-size:34px;font-weight:700}.prix small{font-family:"Instrument Sans",Arial,sans-serif;font-size:15px;font-weight:400}
.gris{color:#5c5246}
section{margin-bottom:24px}
details{border:1px solid #d9ccb0;border-radius:10px;background:#fffaf0;overflow:hidden;margin-bottom:10px}
summary{cursor:pointer;list-style:none;background:#2b2622;color:#faf5eb;padding:14px 16px;min-height:20px;display:flex;justify-content:space-between;gap:12px}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";font-weight:700}
details[open] summary::after{content:"−"}
.ligne{display:flex;flex-wrap:wrap;align-items:center;gap:6px 16px;padding:12px 16px;border-top:1px solid #eadfc6}
.ligne .dates{flex:2 1 200px}.ligne .vu{flex:1 1 90px;font-size:13px;color:#5c5246}
.ligne .p{font-family:Georgia,'Times New Roman',serif;font-weight:700;font-size:18px}
.bouton{display:inline-block;background:#d9a521;color:#2b2622;font-weight:700;font-size:14px;text-decoration:none;border-radius:8px;padding:12px 16px}
.bouton:hover{background:#c5951a}
.bouton.contour{display:block;text-align:center;background:transparent;border:2px solid #d9a521;margin-top:14px}
.avis{font-size:12.5px;color:#5c5246}
.expire{display:none;background:#f1e7d0;border:1px solid #d9a521;border-radius:10px;padding:12px 16px;margin-bottom:20px;font-weight:700}
.copy{text-align:center;font-size:12px;color:#5c5246;margin:12px 0 0}
.legal{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 8px;margin-top:24px;padding-top:16px;border-top:1px solid #d9ccb0;font-size:13px;text-align:center}
"""


def page_html(a):
    o, dest = a["origine"], a["destination"]
    titre = f"{o['ville']} → {dest['ville']}"
    prix = px(a["prix"])
    nb_escales = a.get("escales", 0)
    mois_html = []
    for i, ((annee, mois), lst) in enumerate(sorted(regrouper_par_mois(a["sejours"]).items())):
        n = len(lst)
        lignes = []
        for s in lst:
            duree = (d(s["retour"]) - d(s["depart"])).days
            lien = lien_google_flights(o["code"], dest["code"], s["depart"], s["retour"])
            lignes.append(
                '<div class="ligne"><div class="dates"><b>'
                f'{e(date_courte(s["depart"]))} au {e(date_courte(s["retour"]))}</b>'
                f'<div class="gris" style="font-size:13px">{duree} jours{(SEP + e(texte_escales(s.get("escales")))) if s.get("escales") is not None else ""}</div></div>'
                f'<div class="vu">Repéré le {e(date_courte(a["repere_le"]))}</div>'
                f'<div class="p">{px(s["prix"])}</div>'
                f'<a class="bouton" href="{e(lien)}" target="_blank" rel="noopener">Voir le vol</a></div>')
        ouvert = " open" if i == 0 else ""
        mois_html.append(
            f'<details{ouvert}><summary><span><b>{MOIS[mois - 1].capitalize()} {annee}</b>{SEP}'
            f'{n} {"séjour" if n == 1 else "séjours"}</span></summary>{"".join(lignes)}</details>')
    photo_src = "../" + e(a.get("photo") or "remplacement.jpg")
    rabais = (f'<div>{e(a["rabais_pct"])} % sous le prix habituel repéré ({px(a["prix_habituel"])})</div>'
              if a.get("rabais_pct") else "")
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>GUALALA ON PART | {e(titre)} {e(prix)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Instrument+Sans:wght@400;700&family=Vollkorn:ital,wght@1,400&display=swap" rel="stylesheet">
<style>{CSS_PAGE}</style>
</head>
<body>
<div class="entete">
<img class="photo" src="../om.jpg" alt="OM, fondateur de GUALALA ON PART" width="96" height="96">
<h1 class="marque" style="font-size:inherit;font-weight:400;font-family:inherit"><a href="https://gualalaonpart.kit.com/"><span class="gualala">GUALALA</span><span class="onpart">ON PART</span></a></h1>
</div>
<div class="expire" id="expire" data-repere="{e(a['repere_le'])}">Ce prix a été repéré il y a plusieurs jours : il est probablement terminé. Vérifie le prix actuel avant de réserver.</div>
<div class="vedette">
<img class="image" src="{photo_src}" alt="{e(dest['ville'])}">
<div class="infos">
<h1>{e(titre)}</h1>
<div class="prix">{e(prix)} <small>aller-retour</small></div>
{rabais}
<div class="gris">{e(SEP.join(x for x in [escales_aubaine(a), compagnie_connue(a), "Prix repéré le " + date_longue(a['repere_le'])] if x))}</div>
</div>
</div>
<section>
<h2>À propos de la destination</h2>
<div>{e(a.get('description', ''))}</div>
</section>
<section>
<h2>Séjours repérés</h2>
<div class="gris" style="margin-bottom:10px">Touche un mois pour voir les séjours repérés.</div>
{"".join(mois_html)}
<a class="bouton contour" href="https://www.google.com/travel/flights?q=Flights%20from%20{e(o["code"])}%20to%20{e(dest["code"])}&curr=CAD&hl=fr" target="_blank" rel="noopener">Voir d'autres dates dans Google Flights</a>
</section>
<p style="margin:16px 0 0;font-family:Arial,Helvetica,sans-serif;font-size:12px;line-height:1.5;color:#5c5246;text-align:center;">Prix repéré le {e(date_longue(a['repere_le']))}. Les prix sont en dollars canadiens, changent rapidement et ne sont pas garantis. Il est recommandé de vérifier le prix et les conditions avant de réserver. Certains liens peuvent être des liens d'affiliation.</p>
<div class="legal">
<a href="https://gualalaonpart.kit.com/">Accueil</a><span>|</span>
<a href="{SITE}/confidentialite.html">Politique de confidentialité</a><span>|</span>
<a href="{SITE}/termes.html">Conditions d'utilisation</a>
</div>
<p class="copy">© 2026 GUALALA ON PART, une marque de SALIQA Créations</p>
<script>
(function(){{var b=document.getElementById("expire");var t=new Date(b.dataset.repere+"T00:00:00");
if((Date.now()-t.getTime())/86400000>{JOURS_AVANT_EXPIRATION}){{b.style.display="block";}}}})();
</script>
</body>
</html>
"""


def champ_courriel(libelle, valeur, gros=False, dernier=False):
    taille = "22px;font-weight:bold" if gros else "15px"
    police = "font-family:Georgia,'Times New Roman',serif;" if gros else ""
    pad = "" if dernier else ' style="padding-bottom:14px;"'
    return (f'<tr><td{pad}><div style="font-family:Georgia,\'Times New Roman\',serif;font-size:13px;font-weight:bold;letter-spacing:1px;color:#7a5a00;">{libelle}</div>'
            f'<div style="{police}font-size:{taille};color:#2b2622;">{valeur}</div></td></tr>')


def courriel_html(a, avertissement=""):
    o, dest = a["origine"], a["destination"]
    url = f"{SITE}/aubaines/{a['id']}.html"
    rabais = (f'{e(a["rabais_pct"])} % sous le prix habituel repéré ({px(a["prix_habituel"])})'
              if a.get("rabais_pct") else "—")
    cie, esc_txt = compagnie_connue(a), escales_aubaine(a)
    lignes = [
        ("DÉPART", f'{e(o["ville"])} ({e(o["code"])})', False),
        ("DESTINATION", f'{e(dest["ville"])}, {e(dest["pays"])} ({e(dest["code"])})', False),
        ("PRIX ALLER-RETOUR", f'{px(a["prix"])}', True),
        ("RABAIS", rabais, False),
        ("DATES", e(resume_dates(a["sejours"])), False),
    ]
    if cie:
        lignes.append(("COMPAGNIE AÉRIENNE", e(cie + (f" ({esc_txt.lower()})" if esc_txt else "")), False))
    elif esc_txt:
        lignes.append(("ESCALES", e(esc_txt), False))
    champs = "\n".join(champ_courriel(l, v, gros=g, dernier=(i == len(lignes) - 1))
                       for i, (l, v, g) in enumerate(lignes))
    bandeau = (f'<tr><td style="background:#c0392b;color:#ffffff;font-weight:bold;font-size:14px;padding:10px 14px;border-radius:8px;">'
               f'⚠ NE PAS ENVOYER : {e(avertissement)}</td></tr>\n<tr><td style="height:12px;"></td></tr>\n') if avertissement else ""
    return f"""<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:600px;margin:0 auto;font-family:Arial,Helvetica,sans-serif;color:#2b2622;-webkit-text-size-adjust:100%;text-size-adjust:100%;">
{bandeau}<tr><td style="background:#f1e7d0;border-radius:10px;padding:20px;font-family:Arial,Helvetica,sans-serif;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">
{champs}
</table>
</td></tr>
<tr><td style="padding-top:20px;">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" bgcolor="#d9a521" style="border-radius:8px;">
<a href="{e(url)}" style="display:block;padding:16px 20px;font-size:16px;font-weight:bold;color:#2b2622;text-decoration:none;">Voir les détails de cette aubaine</a>
</td></tr></table>
</td></tr>
<tr><td align="center" style="padding-top:16px;font-size:12px;line-height:1.5;color:#5c5246;text-align:center;">Prix repéré le {e(date_longue(a['repere_le']))}. Les prix sont en dollars canadiens, changent rapidement et ne sont pas garantis. Il est recommandé de vérifier le prix et les conditions avant de réserver. Certains liens peuvent être des liens d'affiliation.</td></tr>
</table>
"""


def a_completer(a):
    """Retourne la raison pour laquelle l'aubaine ne doit pas être publiée."""
    if a.get("verifie") is not True:
        return "prix à vérifier dans Google Flights"
    if not a.get("photo"):
        return "photo à ajouter"
    champs = [a.get("description", ""),
              a["destination"].get("ville", ""), a["destination"].get("pays", "")]
    if any((not c) or "[" in str(c) for c in champs):
        return "texte à écrire"
    return ""


LIEN_FICHES = "https://github.com/gualalaonpart/gualalaonpart.github.io/blob/main/data/fiches-kit/"
FICHIER_APERCU = RACINE / "data" / "apercu-du-jour.md"
MARQUEUR = "## Tes fiches pour Kit"
SUFFIXE = "-verifie"


def maj_apercu(fiches):
    """Ajoute (ou remplace) sous l'aperçu du jour la liste des fiches récentes."""
    if not FICHIER_APERCU.exists() or not fiches:
        return
    texte = FICHIER_APERCU.read_text(encoding="utf-8")
    texte = texte.split(MARQUEUR)[0].rstrip() + "\n"
    lignes = ["", MARQUEUR, ""]
    for f in fiches:
        etat = "prêt" if not f["raison"] else f["raison"]
        if f.get("google"):
            etat += f" · Google Flights montre {f['google']}\u00a0$ pour ces dates"
        lignes.append(f"- {f['titre']} : [fiche]({LIEN_FICHES}{f['id']}.html) · {etat}")
    FICHIER_APERCU.write_text(texte + "\n".join(lignes) + "\n", encoding="utf-8")


def main():
    DOSSIER_PAGES.mkdir(exist_ok=True)
    DOSSIER_COURRIELS.mkdir(parents=True, exist_ok=True)
    fichiers = sorted(p for p in DOSSIER_SOURCES.glob("*.json") if not p.name.startswith("_"))
    if not fichiers:
        print("Aucune aubaine (fichiers data/fiches-kit/*.json).")
        return
    fiches = []
    for p in fichiers:
        a = json.loads(p.read_text(encoding="utf-8"))
        base = p.stem[:-len(SUFFIXE)] if p.stem.endswith(SUFFIXE) else p.stem
        a["id"] = base
        if p.stem != base:  # version vérifiée : on retire les anciens fichiers non vérifiés du même nom
            for vieux in (DOSSIER_SOURCES / f"{base}.json", DOSSIER_COURRIELS / f"{base}.html"):
                vieux.unlink(missing_ok=True)
        a["sejours"] = sejours_proches(a.get("sejours") or [])
        if not a.get("sejours"):
            print(f"{p.name} : aucun séjour, ignoré.")
            continue
        raison = a_completer(a)
        if raison:
            # Fiche avec avertissement rouge : jamais de page publique tant que ce n'est pas complet
            (DOSSIER_COURRIELS / f"{p.stem}.html").write_text(courriel_html(a, raison), encoding="utf-8")
            print(f"{p.name} : fiche avec avertissement ({raison}), pas de page.")
        else:
            (DOSSIER_PAGES / f"{base}.html").write_text(page_html(a), encoding="utf-8")
            (DOSSIER_COURRIELS / f"{p.stem}.html").write_text(courriel_html(a), encoding="utf-8")
            print(f"OK : aubaines/{base}.html et data/fiches-kit/{p.stem}.html")
        if (date.today() - date.fromisoformat(a["repere_le"])).days <= 3:
            fiches.append({"id": p.stem, "raison": raison, "google": a.get("prix_google_detection"),
                           "titre": f'{a["origine"]["ville"]} → {a["destination"]["ville"]}, {px(a["prix"])} (-{a.get("rabais_pct", 0)} %)'})
    maj_apercu(fiches)


if __name__ == "__main__":
    main()
