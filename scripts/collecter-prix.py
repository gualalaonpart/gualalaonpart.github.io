"""Collecte quotidienne des prix.

Pour chaque ville de départ et chaque destination, demande à Travelpayouts
(Aviasales) le prix aller-retour le plus bas repéré récemment, puis ajoute
le résultat à data/memoire-prix.json (historique).
Ces prix viennent du cache : ce ne sont pas des prix garantis.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ORIGINS = ["YUL", "YQB", "YOW"]

DESTINATIONS = [
    "PAR", "LON", "ROM", "LIS", "MAD", "BCN", "AMS", "DUB", "ATH", "IST", "CUN", "PUJ", "MEX", "BKK", "TYO",
    "MIL", "BER", "MUC", "VIE", "PRG", "BUD", "CPH", "ZRH", "BRU", "EDI", "NCE", "OPO", "VCE", "NAP", "DXB", "DEL", "SEL", "SIN", "HKG", "MNL", "SGN", "SYD", "CMN", "RAK", "CAI", "HAV", "VRA", "SJO", "PTY", "BOG", "LIM", "SCL", "BUE", "SAO", "RIO", "SXM", "MBJ", "NAS", "PVR", "SJD",
    "DPS", "HKT", "CNX", "KBV", "USM", "KUL", "HAN", "DAD", "BJS", "SHA", "TPE", "OSA", "CMB", "MLE", "KTM", "BOM", "GOI", "JKT", "CEB", "AKL", "MEL", "PPT", "NAN", "JNB", "CPT", "NBO", "ZNZ", "DKR", "ABJ", "DLA", "TUN", "ALG", "ADD", "MRU", "RUN", "TNR", "HRG", "SSH", "AMM", "DOH", "AUH", "AGP", "PMI", "IBZ", "TFS", "LPA", "SVQ", "VLC", "FAO", "FLR", "WAW", "KRK", "HEL", "OSL", "STO", "KEF", "MAN", "LYS", "MRS", "GVA", "SPU", "DBV", "HER", "JTR", "MLA", "OTP", "SOF", "BEG", "LCA", "TLL", "NYC", "LAX", "MIA", "LAS", "SFO", "MCO", "FLL", "HNL", "BOS", "CHI", "SDQ", "POP", "SJU", "AUA", "CUR", "BGI", "UVF", "PTP", "FDF", "CZM", "MID", "GDL", "UIO", "CUZ", "MDE", "CTG", "SAL", "LIR", "GUA",
    "MZT", "ZIH", "HUX", "CCC", "CYO", "HOG", "SNU", "LRM", "KIN", "PLS", "RTB", "BZE", "ADZ",
    "TPA", "PBI", "RSW", "PHX", "SEA", "ATL",
    "FRA", "AYT", "PDL", "FNC", "JMK", "RHO", "CFU", "BLQ", "BIO", "GLA", "AGA",
    "BNE", "PER",
]
# Enlève les doublons éventuels en gardant l'ordre
DESTINATIONS = list(dict.fromkeys(DESTINATIONS))

URL = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"
PAUSE = 0.5
FICHIER = Path(__file__).resolve().parent.parent / "data" / "memoire-prix.json"
ANCIEN_FICHIER = Path(__file__).resolve().parent.parent / "data" / "prices.json"


def migrer_memoire():
    """Sécurité : si la mémoire porte encore son ancien nom, on la déplace (jamais de mémoire vide)."""
    if not FICHIER.exists() and ANCIEN_FICHIER.exists():
        ANCIEN_FICHIER.rename(FICHIER)
        print("Mémoire des prix déplacée : prices.json -> memoire-prix.json")


def fetch(token, origine, destination):
    params = urllib.parse.urlencode({
        "origin": origine,
        "destination": destination,
        "one_way": "false",
        "currency": "cad",
        "sorting": "price",
        "limit": 1,
    })
    requete = urllib.request.Request(
        f"{URL}?{params}", headers={"X-Access-Token": token})
    with urllib.request.urlopen(requete, timeout=30) as reponse:
        return json.loads(reponse.read().decode("utf-8"))


def main():
    token = os.environ.get("TRAVELPAYOUTS_TOKEN", "").strip()
    if not token:
        print("Jeton absent (TRAVELPAYOUTS_TOKEN).")
        sys.exit(1)

    migrer_memoire()
    if FICHIER.exists():
        historique = json.loads(FICHIER.read_text(encoding="utf-8"))
        if not isinstance(historique, list):
            print("Format inattendu dans memoire-prix.json : arrêt sans rien écrire.")
            sys.exit(1)
    else:
        historique = []

    maintenant = datetime.now(timezone.utc).isoformat(timespec="seconds")
    trouves = 0
    erreurs = 0
    total = 0

    for origine in ORIGINS:
        for destination in DESTINATIONS:
            total += 1
            try:
                reponse = fetch(token, origine, destination)
            except urllib.error.HTTPError as e:
                erreurs += 1
                print(f"Erreur HTTP {e.code} : {origine}-{destination}")
                time.sleep(PAUSE)
                continue
            except Exception as e:  # réseau, délai dépassé, etc.
                erreurs += 1
                print(f"Erreur : {origine}-{destination} ({type(e).__name__})")
                time.sleep(PAUSE)
                continue

            offres = reponse.get("data") or []
            if offres:
                o = offres[0]
                historique.append({
                    "checked": maintenant,
                    "origin": origine,
                    "destination": destination,
                    "price": o.get("price"),
                    "departure_at": o.get("departure_at"),
                    "return_at": o.get("return_at"),
                    "transfers": o.get("transfers"),
                    "airline": o.get("airline"),
                })
                trouves += 1
                print(f"{origine} -> {destination} : {o.get('price')} $ ({o.get('transfers')} escale(s), {o.get('airline')}) {str(o.get('departure_at') or '')[:10]} au {str(o.get('return_at') or '')[:10]}")
            time.sleep(PAUSE)

    FICHIER.parent.mkdir(parents=True, exist_ok=True)
    FICHIER.write_text(
        json.dumps(historique, ensure_ascii=False), encoding="utf-8")
    print(f"{trouves} prix trouvés sur {total} recherches ({erreurs} erreurs).")

    # Si tout a échoué, on le signale (exécution en rouge dans GitHub)
    if trouves == 0 and erreurs > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
