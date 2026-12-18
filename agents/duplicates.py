"""AGENT DUPLICATE CHECKER: grupează anunțurile identice din surse diferite. Nu șterge niciodată; alege anunțul principal afișat.

Candidați: același angajator ȘI aceeași localitate (sau ambele remote). Anunțurile aceluiași angajator în orașe diferite NU sunt duplicate.
"""
import uuid
from .common import norm

SINONIME = {"developer": "programator", "programmer": "programator", "driver": "sofer", "tester": "tester", "casier": "casier", "cashier": "casier"}
STOP = {"categoria", "de", "la", "the", "si", "cu", "in", "pentru"}
NS = uuid.UUID("3a5d9c0e-1b2f-4d11-8a77-5c0d0e1f2a33")


def tokeni_titlu(t):
    return {SINONIME.get(x, x) for x in norm(t).split() if x not in STOP}


def tokeni_desc(t):
    return {x for x in norm(t).split() if len(x) > 3}


def jaccard(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0


def scor(a, b):
    return round(0.7 * jaccard(tokeni_titlu(a["titlu"]), tokeni_titlu(b["titlu"])) +
                 0.3 * jaccard(tokeni_desc(a["descriere_completa"]), tokeni_desc(b["descriere_completa"])), 2)


def _acelasi_loc(a, b):
    if a.get("localitate_nume") and a.get("localitate_nume") == b.get("localitate_nume"):
        return True
    return a.get("precizie_geo") == b.get("precizie_geo") == "tara"


def _completitudine(a):
    return sum(v not in (None, "", [], {}) for v in a.values())


def grupeaza(batch, db, prioritati, config):
    """Atribuie `grup_duplicate_id`, `duplicat_tip`, `duplicat_scor` anunțurilor din lot.
    Returnează {id_anunt_din_baza: grup_id} pentru anunțurile existente care intră într-un grup (le aplică DATABASE, cu istoric)."""
    sigur, posibil = config["duplicate"]["prag_sigur"], config["duplicate"]["prag_posibil"]
    de_setat = {}
    procesate = []
    for r in batch:
        r.setdefault("duplicat_tip", "distinct")
        r["duplicat_scor"] = None
        cand = [x for x in list(db.values()) + procesate
                if x["id"] != r["id"] and x["sursa_id"] != r["sursa_id"] and r.get("angajator_id") and x.get("angajator_id") == r["angajator_id"]
                and x.get("stare_moderare") != "respins" and _acelasi_loc(r, x)]
        best, best_s = None, 0
        for x in cand:
            s = scor(r, x)
            if s > best_s:
                best, best_s = x, s
        if best and best_s >= sigur:
            gid = best.get("grup_duplicate_id") or de_setat.get(best["id"]) or str(uuid.uuid5(NS, best["id"]))
            if best["id"] in db:
                if best.get("grup_duplicate_id") != gid:
                    de_setat[best["id"]] = gid
            else:
                best["grup_duplicate_id"] = gid
            r.update(grup_duplicate_id=gid, duplicat_tip="cross_sursa", duplicat_scor=best_s)
        elif best and best_s >= posibil:
            r.update(duplicat_tip="posibil_duplicat", duplicat_scor=best_s, potrivit_cu=best["id"])
        procesate.append(r)
    return de_setat


def recalculeaza_principali(db, prioritati):
    """Alege, în fiecare grup, anunțul afișat: sursa cu prioritate mai mare, apoi cel mai complet, apoi cel mai vechi. Returnează ID-urile schimbate."""
    grupuri = {}
    for a in db.values():
        grupuri.setdefault(a.get("grup_duplicate_id"), []).append(a)
    schimbate = []
    for gid, membri in grupuri.items():
        if gid is None:
            for a in membri:
                if not a.get("este_principal_in_grup"):
                    a["este_principal_in_grup"] = True
                    schimbate.append(a["id"])
            continue
        eligibili = [a for a in membri if a["stare_ciclu"] in ("activ", "posibil_indisponibil") and a["stare_moderare"] in ("auto_aprobat", "aprobat")]
        alesi = max(eligibili, key=lambda a: (prioritati.get(a["sursa_id"], 0), _completitudine(a), -int(a["prima_colectare"][:10].replace("-", "")))) if eligibili else None
        for a in membri:
            nou = bool(alesi and a["id"] == alesi["id"])
            if a.get("este_principal_in_grup") != nou:
                a["este_principal_in_grup"] = nou
                schimbate.append(a["id"])
    return schimbate
