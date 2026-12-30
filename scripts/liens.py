"""Lien Google Flights prérempli (partagé par la détection et les fiches)."""
import base64
from urllib.parse import quote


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
