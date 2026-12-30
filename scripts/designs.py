"""Les designs de la fiche (courriel Kit) et de la page d'une aubaine.

Chaque design reçoit un dictionnaire `c` déjà préparé par generer-fiches.py : tous les textes
sont déjà protégés pour le HTML. Rien n'est inventé ici : on ne fait que mettre en forme.

Fiches (courriel, tableaux HTML sûrs pour Gmail/Outlook, polices Arial et Georgia) :
  A1 billet classique, A2 billet avec talon, A3 carte d'embarquement,
  B1 affiche classique, B2 gros prix, B3 carte postale.
Pages (site) : B1 photo plein cadre, B2 étiquette de prix, B3 tuiles.
Couleurs : charcoal #403C3A, brun #2b2622, doré #d9a521 (texte doré #7a5a00), beige #efe3c8. Aucun bleu.
"""

BRUN, CHARBON, DORE, DORE_TXT, BEIGE, SABLE, GRIS = "#2b2622", "#403C3A", "#d9a521", "#7a5a00", "#efe3c8", "#e3d8bf", "#5c5246"
ARIAL = "Arial,Helvetica,sans-serif"
GEORGIA = "Georgia,'Times New Roman',serif"


# ---------------------------------------------------------------- pièces communes (courriel)
def _table(inner, style="", width="100%"):
    return (f'<table role="presentation" width="{width}" cellpadding="0" cellspacing="0" '
            f'style="{style}">{inner}</table>')


def _photo(c, pad=""):
    return (f'<img src="{c["photo_url"]}" alt="{c["d_ville"]}" width="600" '
            f'style="display:block;width:100%;max-width:100%;height:auto;border:0;{pad}">')


def _bouton(c, texte, fond, couleur, rayon="10px", bordure=""):
    return (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
            f'<td align="center" bgcolor="{fond}" style="border-radius:{rayon};{bordure}">'
            f'<a href="{c["url"]}" style="display:block;padding:15px 20px;font-family:{ARIAL};font-size:16px;'
            f'font-weight:bold;color:{couleur};text-decoration:none;">{texte}</a></td></tr></table>')


def _pied(c, couleur=GRIS):
    return (f'<div style="font-family:{ARIAL};font-size:12px;line-height:1.5;color:{couleur};">'
            f'Prix repéré le {c["repere"]}. Les prix sont en dollars canadiens, changent rapidement et ne sont pas garantis. '
            f'Il est recommandé de vérifier le prix et les conditions avant de réserver. Certains liens peuvent être des liens d\'affiliation.</div>')


def _etiq(texte, couleur=DORE_TXT, taille=12):
    return (f'<div style="font-family:{GEORGIA};font-size:{taille}px;font-weight:bold;letter-spacing:1px;'
            f'color:{couleur};">{texte}</div>')


def _val(texte, taille=15, couleur=BRUN):
    return f'<div style="font-family:{ARIAL};font-size:{taille}px;line-height:1.4;color:{couleur};margin-top:3px;">{texte}</div>'


def _desc(c):
    return (f'<div style="font-family:{ARIAL};font-size:15px;line-height:1.5;color:{BRUN};">{c["desc"]}</div>'
            if c.get("desc") else "")


def _rang(inner, pad="0"):
    return f'<tr><td style="padding:{pad};">{inner}</td></tr>'


def _sur_fond(contenu, ext="#f4efe6"):
    """Carte posée sur un fond (comme dans le courriel Kit)."""
    return _table(f'<tr><td style="padding:0;">{contenu}</td></tr>', "max-width:600px;margin:0 auto;")


def _deux_colonnes(g, d, fond=BEIGE, espace=10):
    cell = lambda x: (f'<td width="50%" valign="top" bgcolor="{fond}" style="background:{fond};border-radius:10px;padding:12px;border:3px solid #ffffff;">{x}</td>')
    return _table(f'<tr>{cell(g)}<td width="{espace}" style="font-size:1px;">&nbsp;</td>{cell(d)}</tr>')


def _escales_val(c):
    return c.get("cie_esc") or c.get("escales") or ""


# ---------------------------------------------------------------- A1 billet classique
def fiche_A1(c):
    codes = _table(
        f'<tr><td align="left" valign="top"><div style="font-family:{GEORGIA};font-weight:bold;font-size:44px;line-height:1;color:{BRUN};">{c["o_code"]}</div>'
        f'<div style="font-family:{ARIAL};font-size:13px;color:{GRIS};margin-top:4px;">{c["o_ville"]}</div></td>'
        f'<td align="center" style="font-family:{ARIAL};font-size:26px;color:{DORE};">&rarr;</td>'
        f'<td align="right" valign="top"><div style="font-family:{GEORGIA};font-weight:bold;font-size:44px;line-height:1;color:{BRUN};">{c["d_code"]}</div>'
        f'<div style="font-family:{ARIAL};font-size:13px;color:{GRIS};margin-top:4px;">{c["d_ville"]}, {c["d_pays"]}</div></td></tr>')
    prix = (_etiq("PRIX ALLER-RETOUR", taille=13) + _table(
        f'<tr><td valign="middle"><div style="font-family:{GEORGIA};font-weight:bold;font-size:52px;line-height:1;color:{BRUN};">{c["prix"]}</div></td>'
        f'<td align="right" valign="middle" width="92"><table role="presentation" cellpadding="0" cellspacing="0"><tr><td align="center" valign="middle" width="88" height="88" bgcolor="{DORE}" '
        f'style="width:88px;height:88px;border-radius:44px;font-family:{ARIAL};font-weight:bold;font-size:26px;line-height:1.1;color:{BRUN};">&minus;{c["rabais"]}&nbsp;%'
        f'<div style="font-family:{ARIAL};font-weight:normal;font-size:11px;">de rabais</div></td></tr></table></td></tr>') +
            f'<div style="font-family:{ARIAL};font-size:14px;color:{GRIS};margin-top:6px;">{c["rabais_txt"]}.</div>')
    cases = _deux_colonnes(_etiq("ESCALES") + _val(_escales_val(c)), _etiq("DATES") + _val(c["dates"]))
    corps = (_rang(codes, "20px 18px 6px") +
             f'<tr><td style="padding:14px 0 0;"><div style="border-top:2px dashed #cdbf9e;font-size:1px;line-height:1px;">&nbsp;</div></td></tr>' +
             _rang(prix, "18px 18px 0") + _rang(cases, "18px 18px 0") + _rang(_desc(c), "18px 18px 0") +
             _rang(_bouton(c, "Voir les séjours et les prix", DORE, BRUN), "18px 18px 0") + _rang(_pied(c), "16px 18px 18px"))
    return _table(
        f'<tr><td bgcolor="{CHARBON}" style="padding:12px 18px;font-family:{ARIAL};font-size:12px;letter-spacing:2px;font-weight:bold;color:{BEIGE};">AUBAINE DU JOUR · GUALALA ON PART</td></tr>'
        f'<tr><td>{_photo(c)}</td></tr>' + corps,
        f"max-width:600px;margin:0 auto;background:#ffffff;border:1px solid {SABLE};border-radius:14px;overflow:hidden;color:{BRUN};")


# ---------------------------------------------------------------- A2 billet avec talon
def fiche_A2(c):
    haut = _table(
        f'<tr><td style="font-family:{ARIAL};font-size:12px;letter-spacing:2px;font-weight:bold;color:{BRUN};">AUBAINE DU JOUR<br>GUALALA ON PART</td>'
        f'<td align="right" style="font-family:{GEORGIA};font-weight:bold;font-size:44px;line-height:1;color:{BRUN};">&minus;{c["rabais"]}&nbsp;%</td></tr>')
    codes = _table(
        f'<tr><td align="left" valign="top"><div style="font-family:{GEORGIA};font-weight:bold;font-size:40px;line-height:1;color:{BRUN};">{c["o_code"]}</div>'
        f'<div style="font-family:{ARIAL};font-size:13px;color:{GRIS};margin-top:4px;">{c["o_ville"]}</div></td>'
        f'<td align="center" style="font-family:{ARIAL};font-size:26px;color:{DORE_TXT};">&rarr;</td>'
        f'<td align="right" valign="top"><div style="font-family:{GEORGIA};font-weight:bold;font-size:40px;line-height:1;color:{BRUN};">{c["d_code"]}</div>'
        f'<div style="font-family:{ARIAL};font-size:13px;color:{GRIS};margin-top:4px;">{c["d_ville"]}, {c["d_pays"]}</div></td></tr>')
    talon = _table(
        f'<tr><td valign="middle"><div style="font-family:{ARIAL};font-size:12px;letter-spacing:2px;font-weight:bold;color:{BEIGE};">PRIX ALLER-RETOUR</div>'
        f'<div style="font-family:{GEORGIA};font-weight:bold;font-size:50px;line-height:1.05;color:{DORE};">{c["prix"]}</div></td>'
        f'<td align="right" valign="middle" style="font-family:{ARIAL};font-size:13px;line-height:1.5;color:{BEIGE};">{c["rabais_txt"]}</td></tr>')
    ligne = lambda l, v, bord=True: (f'<div style="padding:12px 0;{"border-bottom:1px solid " + SABLE + ";" if bord else ""}">{_etiq(l)}{_val(v)}</div>')
    details = ligne("DATES", c["dates"]) + ligne("ESCALES", _escales_val(c))
    return _table(
        f'<tr><td bgcolor="{DORE}" style="padding:14px 18px;">{haut}</td></tr>'
        f'<tr><td>{_photo(c)}</td></tr>' + _rang(codes, "20px 18px") +
        f'<tr><td style="border-top:2px dashed #cdbf9e;font-size:1px;line-height:1px;">&nbsp;</td></tr>'
        f'<tr><td bgcolor="{CHARBON}" style="padding:18px;">{talon}</td></tr>' +
        _rang(details + f'<div style="height:6px;font-size:1px;">&nbsp;</div>' + _desc(c), "6px 18px 0") +
        _rang(_bouton(c, "Voir les séjours et les prix", DORE, BRUN), "18px 18px 0") + _rang(_pied(c), "16px 18px 18px"),
        f"max-width:600px;margin:0 auto;background:#ffffff;border:1px solid {SABLE};border-radius:14px;overflow:hidden;color:{BRUN};")


# ---------------------------------------------------------------- A3 carte d'embarquement
def _code_barres():
    larg = [3, 6, 2, 4, 2, 7, 3, 2, 5, 3, 7, 2, 4, 3, 6, 2, 5, 3, 2, 7, 3, 4, 2, 6]
    tds = []
    for i, w in enumerate(larg):
        tds.append(f'<td width="{w}" height="44" bgcolor="{BRUN}" style="font-size:1px;line-height:1px;">&nbsp;</td>'
                   f'<td width="3" style="font-size:1px;line-height:1px;">&nbsp;</td>')
    return _table("<tr>" + "".join(tds) + "</tr>", "", width="")


def fiche_A3(c):
    mono = "'Courier New',Courier,monospace"
    petit = lambda t: f'<div style="font-family:{mono};font-size:11px;color:{GRIS};">{t}</div>'
    trait = f'<div style="border-top:1px dashed {BRUN};font-size:1px;line-height:1px;margin:14px 0;">&nbsp;</div>'
    entete = _table(f'<tr><td style="font-family:{mono};font-weight:bold;font-size:13px;letter-spacing:2px;color:{BRUN};">CARTE D\'EMBARQUEMENT</td>'
                    f'<td align="right" style="font-family:{mono};font-size:12px;color:{BRUN};">{c["repere_num"]}</td></tr>')
    codes = _table(
        f'<tr><td valign="top">{petit("DE")}<div style="font-family:{GEORGIA};font-weight:bold;font-size:46px;line-height:1.05;color:{BRUN};">{c["o_code"]}</div>'
        f'<div style="font-family:{ARIAL};font-size:13px;color:{BRUN};">{c["o_ville"]}</div></td>'
        f'<td align="right" valign="top">{petit("À")}<div style="font-family:{GEORGIA};font-weight:bold;font-size:46px;line-height:1.05;color:{BRUN};">{c["d_code"]}</div>'
        f'<div style="font-family:{ARIAL};font-size:13px;color:{BRUN};">{c["d_ville"]}, {c["d_pays"]}</div></td></tr>')
    prix = _table(
        f'<tr><td valign="top">{petit("PRIX ALLER-RETOUR")}<div style="font-family:{GEORGIA};font-weight:bold;font-size:40px;line-height:1.1;color:{BRUN};">{c["prix"]}</div></td>'
        f'<td align="right" valign="top">{petit("RABAIS")}<span style="font-family:{GEORGIA};font-weight:bold;font-size:40px;line-height:1.1;color:{BRUN};background:{DORE};padding:0 10px;">&minus;{c["rabais"]}&nbsp;%</span></td></tr>')
    fond = ("<tr><td style=\"padding:16px;\">" + entete +
            f'<div style="height:14px;font-size:1px;">&nbsp;</div>{_photo(c)}'
            f'<div style="height:14px;font-size:1px;">&nbsp;</div>{codes}{trait}{prix}'
            f'<div style="font-family:{ARIAL};font-size:13px;color:{GRIS};margin-top:4px;">{c["rabais_txt"]}.</div>{trait}'
            f'{petit("DATES")}{_val(c["dates"])}<div style="height:12px;font-size:1px;">&nbsp;</div>{petit("ESCALES")}{_val(_escales_val(c))}'
            f'<div style="height:14px;font-size:1px;">&nbsp;</div>{_desc(c)}<div style="height:16px;font-size:1px;">&nbsp;</div>{_code_barres()}'
            f'<div style="height:16px;font-size:1px;">&nbsp;</div>'
            + _bouton(c, "Voir les séjours et les prix", DORE, BRUN, "4px", f"border:2px solid {BRUN};") +
            f'<div style="height:14px;font-size:1px;">&nbsp;</div>{_pied(c)}</td></tr>')
    return _table(fond, f"max-width:600px;margin:0 auto;background:#fffaf0;border:2px solid {BRUN};border-radius:6px;color:{BRUN};")


# ---------------------------------------------------------------- B1 affiche classique
def _rangee_info(l, v, dernier=False):
    bord = "" if dernier else f"border-bottom:1px solid {SABLE};"
    return f'<tr><td style="padding:14px 0;{bord}">{_etiq(l)}{_val(v)}</td></tr>'


def fiche_B1(c):
    bande = (f'<tr><td bgcolor="{CHARBON}" style="padding:16px 18px;"><div style="font-family:{ARIAL};font-size:12px;letter-spacing:2px;color:{BEIGE};">'
             f'{c["o_ville"].upper()} &rarr; {c["d_ville"].upper()}</div>'
             f'<div style="font-family:{GEORGIA};font-weight:bold;font-size:38px;line-height:1.1;color:#ffffff;margin-top:4px;">{c["d_ville"]}</div>'
             f'<div style="font-family:{ARIAL};font-size:14px;color:{BEIGE};margin-top:2px;">{c["d_pays"]}</div></td></tr>')
    prix = _table(
        f'<tr><td valign="middle">{_etiq("PRIX ALLER-RETOUR", taille=13)}<div style="font-family:{GEORGIA};font-weight:bold;font-size:58px;line-height:1.05;color:{BRUN};">{c["prix"]}</div></td>'
        f'<td align="right" valign="middle" width="92"><table role="presentation" cellpadding="0" cellspacing="0"><tr><td align="center" valign="middle" width="88" height="88" bgcolor="{DORE}" '
        f'style="width:88px;height:88px;border-radius:44px;font-family:{GEORGIA};font-weight:bold;font-size:26px;line-height:1.1;color:{BRUN};">&minus;{c["rabais"]}&nbsp;%'
        f'<div style="font-family:{ARIAL};font-size:11px;">de rabais</div></td></tr></table></td></tr>')
    infos = _table(_rangee_info("RABAIS", f'{c["rabais_txt"]}') + _rangee_info("DATES", c["dates"]) + _rangee_info("ESCALES", _escales_val(c), True))
    return _table(
        f'<tr><td>{_photo(c)}</td></tr>{bande}<tr><td bgcolor="{BEIGE}" style="padding:20px 18px;">{prix}</td></tr>' +
        _rang(infos, "6px 18px 0") + _rang(_desc(c), "16px 18px 0") +
        _rang(_bouton(c, "Voir les séjours et les prix", CHARBON, "#ffffff", "4px"), "18px 18px 0") + _rang(_pied(c), "16px 18px 20px"),
        f"max-width:600px;margin:0 auto;background:#ffffff;border:1px solid {SABLE};border-radius:6px;overflow:hidden;color:{BRUN};")


# ---------------------------------------------------------------- B2 gros prix
def fiche_B2(c):
    nom = (f'<tr><td bgcolor="{BEIGE}" style="padding:12px 18px;"><div style="font-family:{GEORGIA};font-weight:bold;font-size:30px;line-height:1.1;color:{BRUN};">{c["d_ville"]}</div>'
           f'<div style="font-family:{ARIAL};font-size:13px;color:{GRIS};margin-top:2px;">{c["d_pays"]} · depuis {c["o_ville"]}</div></td></tr>')
    prix = (f'<tr><td bgcolor="{CHARBON}" align="center" style="padding:22px 18px;"><div style="font-family:{ARIAL};font-size:12px;letter-spacing:3px;font-weight:bold;color:{BEIGE};">ALLER-RETOUR</div>'
            f'<div style="font-family:{GEORGIA};font-weight:bold;font-size:80px;line-height:1.05;color:{DORE};">{c["prix"]}</div>'
            f'<div style="margin-top:6px;"><span style="display:inline-block;font-family:{GEORGIA};font-weight:bold;font-size:20px;background:{DORE};color:{BRUN};padding:4px 14px;border-radius:20px;">&minus;{c["rabais"]}&nbsp;%</span></div>'
            f'<div style="font-family:{ARIAL};font-size:14px;color:{BEIGE};margin-top:8px;">{c["rabais_txt"]}</div></td></tr>')
    ligne = lambda l, v: (f'<tr><td style="padding:14px 0;border-bottom:1px solid {SABLE};"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>'
                          f'<td width="80" valign="top">{_etiq(l)}</td><td valign="top" style="font-family:{ARIAL};font-size:15px;color:{BRUN};">{v}</td></tr></table></td></tr>')
    infos = _table(ligne("DATES", c["dates"]) + ligne("ESCALES", _escales_val(c)))
    return _table(
        f'<tr><td>{_photo(c)}</td></tr>{nom}{prix}' + _rang(infos, "6px 18px 0") + _rang(_desc(c), "16px 18px 0") +
        _rang(_bouton(c, "Voir les séjours et les prix", DORE, BRUN, "4px"), "18px 18px 0") + _rang(_pied(c), "16px 18px 20px"),
        f"max-width:600px;margin:0 auto;background:#ffffff;border:1px solid {SABLE};border-radius:6px;overflow:hidden;color:{BRUN};")


# ---------------------------------------------------------------- B3 carte postale
def fiche_B3(c):
    polaroid = _table(f'<tr><td bgcolor="#ffffff" style="padding:12px 12px 16px;border:1px solid #d8c9a6;">{_photo(c)}'
                      f'<div style="font-family:{GEORGIA};font-style:italic;font-size:26px;text-align:center;color:{BRUN};margin-top:14px;">{c["d_ville"]}, {c["d_pays"]}</div></td></tr>')
    tag = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td bgcolor="{DORE}" style="background:{DORE};border-radius:8px;padding:16px 18px;">'
           + _table(f'<tr><td valign="middle"><div style="font-family:{ARIAL};font-size:12px;letter-spacing:2px;font-weight:bold;color:{BRUN};">{c["o_ville"].upper()} &rarr; {c["d_ville"].upper()}</div>'
                    f'<div style="font-family:{GEORGIA};font-weight:bold;font-size:50px;line-height:1.05;color:{BRUN};">{c["prix"]}</div>'
                    f'<div style="font-family:{ARIAL};font-size:13px;color:{BRUN};">aller-retour</div></td>'
                    f'<td align="right" valign="middle" style="font-family:{GEORGIA};font-weight:bold;font-size:40px;line-height:1;color:{BRUN};">&minus;{c["rabais"]}&nbsp;%</td></tr>')
           + '</td></tr></table>')
    col = lambda l, v: f'<td valign="top" style="border-top:2px solid {BRUN};padding-top:8px;">{_etiq(l)}{_val(v)}</td>'
    deux = _table(f'<tr>{col("DATES", c["dates"])}<td width="12" style="font-size:1px;">&nbsp;</td>{col("ESCALES", _escales_val(c))}</tr>')
    contenu = (polaroid + f'<div style="height:20px;font-size:1px;">&nbsp;</div>{tag}'
               f'<div style="font-family:{ARIAL};font-size:14px;color:{GRIS};margin-top:8px;">{c["rabais_txt"]}.</div>'
               f'<div style="height:16px;font-size:1px;">&nbsp;</div>{deux}<div style="height:18px;font-size:1px;">&nbsp;</div>{_desc(c)}'
               f'<div style="height:18px;font-size:1px;">&nbsp;</div>' + _bouton(c, "Voir les séjours et les prix", CHARBON, "#ffffff", "4px") +
               f'<div style="height:16px;font-size:1px;">&nbsp;</div>{_pied(c)}')
    return _table(f'<tr><td bgcolor="{BEIGE}" style="padding:20px;border-radius:6px;">{contenu}</td></tr>', "max-width:600px;margin:0 auto;")


COURRIELS = {"A1": fiche_A1, "A2": fiche_A2, "A3": fiche_A3, "B1": fiche_B1, "B2": fiche_B2, "B3": fiche_B3}


# ================================================================ PAGES (site)
CSS_BASE = """
*{box-sizing:border-box}
html{background:#faf5eb}
body{margin:0;background:#faf5eb;color:#2b2622;font-family:"DM Sans",Arial,Helvetica,sans-serif;line-height:1.45;font-size:15px}
.col{max-width:560px;margin:0 auto;padding-bottom:28px}
.serif{font-family:"DM Serif Display",Georgia,serif;font-weight:400}
.gris{color:#5c5246}
.marque{position:absolute;left:0;right:0;top:0;padding:14px 18px;font-size:13px;letter-spacing:2px;font-weight:700}
.marque a{color:#2b2622;text-decoration:none}
.photo{position:relative}
.photo img{display:block;width:100%;height:auto;aspect-ratio:var(--ratio,4/5);object-fit:cover;background:#ecdfc0}
.pastille{display:inline-block;background:#d9a521;font-weight:700;font-size:14px;padding:6px 12px;border-radius:20px;color:#2b2622}
.btn{display:block;text-align:center;text-decoration:none;font-weight:700;font-size:15px;padding:14px;border-radius:12px;color:#2b2622}
.btn.plein{background:#403C3A;color:#fff}
.btn.contour{border:2px solid #403C3A}
.btn.dore{background:#d9a521}
.btn.dcontour{border:2px solid #d9a521}
.corps{padding:0 18px}
.avis{font-size:12px;line-height:1.5;color:#5c5246;margin:18px 0 0}
.expire{display:none;background:#f1e7d0;border:1px solid #d9a521;border-radius:10px;padding:12px 16px;margin:16px 18px 0;font-weight:700}
.legal{display:flex;flex-wrap:wrap;justify-content:center;gap:4px 8px;margin:24px 18px 0;padding-top:16px;border-top:1px solid #d9ccb0;font-size:13px;text-align:center}
.legal a{color:#2b2622}
.copy{text-align:center;font-size:12px;color:#5c5246;margin:12px 0 0}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.chip{font:inherit;font-weight:700;font-size:14px;cursor:pointer;border-radius:20px;padding:8px 16px;border:1.5px solid #403C3A;background:transparent;color:#2b2622;min-height:40px}
.chip[aria-selected=true]{background:#403C3A;color:#fff}
.panneau[hidden]{display:none}
a.sejour{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:14px 0;border-bottom:1px solid #e3d8bf;text-decoration:none;color:#2b2622}
a.sejour b{font-size:15px;display:block}
a.sejour small{font-size:13px;color:#5c5246}
a.sejour .p{font-size:26px;white-space:nowrap}
a.sejour:hover .p{text-decoration:underline}
"""

JS_ONGLETS = """
(function(){
  var puces=[].slice.call(document.querySelectorAll('.chip')),pans=[].slice.call(document.querySelectorAll('.panneau'));
  puces.forEach(function(p,i){p.addEventListener('click',function(){
    puces.forEach(function(x,j){x.setAttribute('aria-selected',i===j?'true':'false');});
    pans.forEach(function(x,j){x.hidden=i!==j;});});});
  var b=document.getElementById("expire");
  if(b){var t=new Date(b.dataset.repere+"T00:00:00");if((Date.now()-t.getTime())/86400000>3){b.style.display="block";}}
})();
"""


def _entete_page(c, titre):
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>GUALALA ON PART | {titre} {c["prix"]}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;700&family=DM+Serif+Display&display=swap" rel="stylesheet">
<style>{CSS_BASE}</style>
</head>
<body>
<div class="col">
"""


def _pied_page(c, avec_google=True):
    return f"""<p class="avis">Prix repéré le {c["repere"]}. Les prix sont en dollars canadiens, changent rapidement et ne sont pas garantis. Il est recommandé de vérifier le prix et les conditions avant de réserver. Certains liens peuvent être des liens d'affiliation.</p>
</div>
<div class="legal">
<a href="https://gualalaonpart.kit.com/">Accueil</a><span>|</span>
<a href="{c["site"]}/confidentialite.html">Politique de confidentialité</a><span>|</span>
<a href="{c["site"]}/termes.html">Conditions d'utilisation</a>
</div>
<p class="copy">© 2026 GUALALA ON PART, une marque de SALIQA Créations</p>
</div>
<script>{JS_ONGLETS}</script>
</body>
</html>
"""


def _bandeau_expire(c):
    return (f'<div class="expire" id="expire" data-repere="{c["repere_iso"]}">Ce prix a été repéré il y a plusieurs jours : '
            f'il est probablement terminé. Vérifie le prix actuel avant de réserver.</div>')


def _lignes_mois(mois, meilleur=False):
    out = []
    mini = min(s["prix_n"] for s in mois["items"]) if meilleur else None
    for s in mois["items"]:
        tag = ('<small style="font-weight:700;color:#7a5a00;letter-spacing:1px">MEILLEUR PRIX</small>' if meilleur and s["prix_n"] == mini and not any("MEILLEUR" in x for x in out) else "")
        out.append(f'<a class="sejour" href="{s["lien"]}" target="_blank" rel="noopener"><span>{tag}<b>{s["dates"]}</b>'
                   f'<small>{s["duree"]} jours{s["esc"]}</small></span><span class="p serif">{s["prix"]}</span></a>')
    return "".join(out)


def _onglets(c, meilleur=False):
    puces = "".join(f'<button class="chip" type="button" role="tab" aria-selected="{"true" if i == 0 else "false"}">{m["court"]} · {m["n"]}</button>'
                    for i, m in enumerate(c["mois"]))
    pans = "".join(f'<div class="panneau" role="tabpanel"{"" if i == 0 else " hidden"}>{_lignes_mois(m, meilleur)}</div>'
                   for i, m in enumerate(c["mois"]))
    return f'<div class="chips" role="tablist">{puces}</div><div style="margin-top:14px;border-top:1px solid #e3d8bf">{pans}</div>'


def _google_autres(c, style="dcontour"):
    return f'<a class="btn {style}" style="margin-top:12px" href="{c["gf_autres"]}" target="_blank" rel="noopener">Voir d\'autres dates dans Google Flights</a>'


# ---------------------------------------------------------------- page B1 photo plein cadre
def page_B1(c):
    return (_entete_page(c, c["titre"]) +
            f'<div class="photo" style="--ratio:4/5"><img src="{c["photo_page"]}" alt="{c["d_ville"]}"><div class="marque"><a href="https://gualalaonpart.kit.com/">GUALALA ON PART</a></div>'
            f'<div style="position:absolute;left:0;right:0;bottom:0;background:#403C3A;padding:18px 18px 46px;color:#fff"><div style="font-size:13px;letter-spacing:2px;color:#efe3c8">{c["o_ville"].upper()} → {c["d_pays"].upper()}</div>'
            f'<div class="serif" style="font-size:50px;line-height:1.05;margin-top:4px">{c["d_ville"]}</div></div></div>'
            + _bandeau_expire(c) +
            f'<div style="margin:-30px 18px 0;position:relative;background:#fff;border:1px solid #d8c9a6;border-radius:16px;padding:18px;display:flex;align-items:center;justify-content:space-between;gap:10px">'
            f'<div><div class="gris" style="font-size:12px;letter-spacing:1px">ALLER-RETOUR</div><div class="serif" style="font-size:46px;line-height:1.05">{c["prix"]}</div></div>'
            f'<div style="text-align:right"><span class="pastille">{c["rabais"]} % de rabais</span><div class="gris" style="font-size:13px;margin-top:6px">{c["escales"]}</div></div></div>'
            f'<div class="corps" style="padding-top:26px"><div>{c["desc"]}</div>'
            f'<div class="serif" style="font-size:26px;margin:26px 0 4px">Choisis ton mois</div><div class="gris" style="font-size:14px">{c["nb_sejours"]}</div>'
            + _onglets(c) + _google_autres(c) + "</div>" + _pied_page(c))


# ---------------------------------------------------------------- page B2 étiquette de prix
def page_B2(c):
    return (_entete_page(c, c["titre"]) +
            f'<div class="photo" style="--ratio:1/1"><img src="{c["photo_page"]}" alt="{c["d_ville"]}"><div class="marque"><a href="https://gualalaonpart.kit.com/">GUALALA ON PART</a></div>'
            f'<div style="position:absolute;right:18px;bottom:-28px;background:#d9a521;border-radius:14px;padding:12px 18px;text-align:center"><div class="serif" style="font-size:44px;line-height:1">{c["prix"]}</div>'
            f'<div style="font-size:13px;font-weight:700;margin-top:2px">−{c["rabais"]} % · aller-retour</div></div></div>'
            + _bandeau_expire(c) +
            f'<div class="corps" style="padding-top:50px"><div style="font-size:13px;letter-spacing:2px;color:#7a5a00;font-weight:700">{c["d_pays"].upper()} · DEPUIS {c["o_ville"].upper()}</div>'
            f'<h1 class="serif" style="font-size:48px;line-height:1.05;margin:4px 0 0">{c["d_ville"]}</h1>'
            f'<div style="line-height:1.5;margin-top:8px;max-width:260px">{c["desc"]}</div>'
            f'<div style="display:flex;margin-top:22px;border-top:1px solid #cdbf9e;border-bottom:1px solid #cdbf9e">'
            f'<div style="flex:1.2;padding:12px 0;border-right:1px solid #cdbf9e"><div style="font-size:11px;letter-spacing:1px" class="gris">ESCALES</div><div style="font-weight:700;margin-top:2px">{c["escales_court"]}</div></div>'
            f'<div style="flex:1;padding:12px;border-right:1px solid #cdbf9e"><div style="font-size:11px;letter-spacing:1px" class="gris">SÉJOURS</div><div style="font-weight:700;margin-top:2px">{c["n"]}</div></div>'
            f'<div style="flex:1;padding:12px 0 12px 12px"><div style="font-size:11px;letter-spacing:1px" class="gris">RABAIS</div><div style="font-weight:700;margin-top:2px">{c["rabais"]} %</div></div></div>'
            f'<div class="serif" style="font-size:26px;margin:26px 0 4px">Les séjours, par mois</div><div class="gris" style="font-size:14px">{c["nb_sejours"]}</div>'
            + _onglets(c, meilleur=True) + _google_autres(c, "contour") + "</div>" + _pied_page(c))


# ---------------------------------------------------------------- page B3 tuiles
def page_B3(c):
    blocs = []
    for m in c["mois"]:
        tuiles = "".join(
            f'<a href="{s["lien"]}" target="_blank" rel="noopener" style="display:block;background:#fff;border:{"2px solid #d9a521" if s["prix_n"] == m["mini"] else "1px solid #e3d8bf"};border-radius:12px;padding:12px;text-decoration:none;color:#2b2622">'
            f'<div style="font-weight:700;font-size:14px">{s["dates_courtes"]}</div><div class="gris" style="font-size:12px">{s["duree"]} jours</div>'
            f'<div class="serif" style="font-size:28px;margin-top:6px">{s["prix"]}</div></a>' for s in m["items"])
        blocs.append(f'<div style="font-size:12px;letter-spacing:2px;font-weight:700;color:#7a5a00;margin-top:18px">{m["long"].upper()} · {m["n"]} {"SÉJOUR" if m["n"] == 1 else "SÉJOURS"}</div>'
                     f'<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-top:8px">{tuiles}</div>')
    return (_entete_page(c, c["titre"]) +
            f'<div class="photo" style="--ratio:3/2"><img src="{c["photo_page"]}" alt="{c["d_ville"]}"><div class="marque"><a href="https://gualalaonpart.kit.com/">GUALALA ON PART</a></div></div>'
            f'<div style="background:#403C3A;color:#fff;padding:18px"><div style="font-size:13px;letter-spacing:2px;color:#efe3c8">{c["o_ville"].upper()} → {c["d_pays"].upper()}</div>'
            f'<h1 class="serif" style="font-size:46px;line-height:1.05;margin:4px 0 0">{c["d_ville"]}</h1></div>'
            f'<div style="background:#d9a521;padding:16px 18px;display:flex;align-items:center;justify-content:space-between;gap:10px"><div><div style="font-size:12px;letter-spacing:1px;font-weight:700">ALLER-RETOUR</div>'
            f'<div class="serif" style="font-size:46px;line-height:1.05">{c["prix"]}</div></div>'
            f'<div style="text-align:right"><div class="serif" style="font-size:34px;line-height:1">−{c["rabais"]} %</div><div style="font-size:13px;font-weight:700;margin-top:4px">{c["escales"]}</div></div></div>'
            + _bandeau_expire(c) +
            f'<div class="corps" style="padding-top:22px"><div>{c["desc"]}</div>'
            f'<div class="serif" style="font-size:26px;margin:24px 0 2px">Séjours repérés</div><div class="gris" style="font-size:14px">{c["nb_sejours"]}</div>'
            + "".join(blocs) + _google_autres(c, "contour").replace('style="margin-top:12px"', 'style="margin-top:20px"') + "</div>" + _pied_page(c))


PAGES = {"B1": page_B1, "B2": page_B2, "B3": page_B3}
