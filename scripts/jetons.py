"""Compteur de jetons SerpApi (1 jeton = 1 recherche chez Google).
L'interface « Account » de SerpApi ne compte pas dans le quota (vérifié dans leur documentation).
Écrit data/jetons.json et ajoute une section « Jetons SerpApi » à data/apercu-du-jour.md.
Ne fait jamais planter le programme appelant : en cas de problème, il l'écrit et continue.
La clé n'est jamais affichée."""
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
FICHIER = RACINE / "data" / "jetons.json"
APERCU = RACINE / "data" / "apercu-du-jour.md"
TITRE = "## Jetons SerpApi"


def lire_compte(cle):
    with urllib.request.urlopen(f"https://serpapi.com/account.json?api_key={cle}", timeout=30) as r:
        return json.load(r)


def mettre_a_jour(cle=None):
    cle = (cle or os.environ.get("SERPAPI_KEY", "")).strip()
    if not cle:
        return None
    try:
        c = lire_compte(cle)
        restants = int(c["plan_searches_left"])
        par_mois = int(c.get("searches_per_month") or 250)
    except Exception as e:  # jamais de texte d'erreur complet : il pourrait contenir la clé
        print(f"Compteur de jetons : indisponible ({type(e).__name__}).")
        return None
    renouv = next((str(v)[:10] for k, v in c.items() if "renew" in k.lower() and v), "")
    jour = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    FICHIER.parent.mkdir(parents=True, exist_ok=True)
    FICHIER.write_text(json.dumps({"date": jour, "restants": restants, "par_mois": par_mois, "renouvellement": renouv},
                                  ensure_ascii=False, indent=2), encoding="utf-8")
    if APERCU.exists():
        texte = APERCU.read_text(encoding="utf-8")
        avant, _, apres = texte.partition(TITRE)
        suite = ""
        if apres:  # retire l'ancienne section, garde ce qui la suit
            i = apres.find("\n## ")
            suite = apres[i:] if i != -1 else ""
        reste = avant.rstrip() + suite
        bloc = f"{TITRE}\n\nIl te reste {restants} jetons sur {par_mois} ce mois-ci (au {jour})." + (f" Les jetons reviennent à 250 le {renouv}." if renouv else "") + "\n"
        # place la section AVANT « Tes fiches pour Kit » (générer-fiches ne touche pas ce qui précède)
        j = reste.find("\n## Tes fiches pour Kit")
        reste = (reste[:j].rstrip() + "\n\n" + bloc + reste[j:]) if j != -1 else (reste.rstrip() + "\n\n" + bloc)
        APERCU.write_text(reste, encoding="utf-8")
    print(f"Jetons SerpApi restants : {restants} sur {par_mois}")
    return restants
