"""AGENT COMPANY: leagă numele angajatorului de o entitate unică. Fără CUI inventat, fără identificarea angajatorilor confidențiali."""
import re
from .common import norm, anunt_id
import uuid

FORME = r"\b(srl|sa|s r l|s a|scs|snc|pfa|ii)\b"


def nume_normalizat(nume):
    n = re.sub(r"\(.*?\)", " ", nume or "")  # elimină „(exemplu)” și alte paranteze
    n = norm(n)
    return re.sub(FORME, " ", n).strip().replace("  ", " ")


def potriveste(nume_afisat, cui, angajatori):
    """Returnează (angajator_id, angajator_nou: bool, confidential: bool). Modifică `angajatori` (dict id -> înregistrare)."""
    if not nume_afisat or norm(nume_afisat) in ("confidential", "angajator confidential"):
        return None, False, True
    nn = nume_normalizat(nume_afisat)
    for aid, a in angajatori.items():
        if a["nume_normalizat"] == nn:
            if nume_afisat not in a["variante_nume"]:
                a["variante_nume"].append(nume_afisat)
            if cui and not a.get("cui_declarat"):
                a["cui_declarat"] = cui
            return aid, False, False
    aid = str(uuid.uuid5(uuid.UUID("2f0c1b5e-9d1a-4a77-9b1e-0a5d4e7c9b99"), nn))
    angajatori[aid] = {"id": aid, "nume_afisat": re.sub(r"\s*\(.*?\)\s*", " ", nume_afisat).strip(), "nume_normalizat": nn, "variante_nume": [nume_afisat],
                       "cui_declarat": cui, "verificat": False,
                       "nota_verificare": "CUI declarat de sursă, neconfirmat în registre oficiale" if cui else "neverificat"}
    return aid, True, False
