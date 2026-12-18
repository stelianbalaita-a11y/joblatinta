"""AGENT CLASSIFIER: categorie din taxonomia activă (citită din config/taxonomie.json), cu scor de încredere și motiv."""
from .common import norm


def clasifica(titlu, text, taxonomie, prag):
    nt, nd = " " + norm(titlu) + " ", " " + norm(text) + " "
    scoruri, dovezi = {}, {}
    for c in taxonomie["categorii"]:
        if not c.get("activ"):
            continue
        s, d = 0, []
        for kw in c["cuvinte_cheie"]:
            k = " " + norm(kw) + " "
            cuvinte = len(k.split())
            if k in nt:
                s += 3 * cuvinte
                d.append(f"titlu: „{kw}”")
            if k in nd:
                s += 1
                d.append(f"text: „{kw}”")
        if s:
            scoruri[c["id"]], dovezi[c["id"]] = s, d
    if not scoruri:
        return {"categorie_id": None, "categorii_secundare": [], "scor_incredere_clasificare": 0.0, "motiv_clasificare": "niciun cuvânt cheie potrivit",
                "titlu_normalizat": titlu.strip()}
    ordine = sorted(scoruri.items(), key=lambda x: -x[1])
    top, s1 = ordine[0]
    s2 = ordine[1][1] if len(ordine) > 1 else 0
    incredere = round(s1 / (s1 + s2) * min(1.0, s1 / 4), 2)
    sec = [i for i, s in ordine[1:3] if s >= 3 and s >= 0.5 * s1]
    return {"categorie_id": top, "categorii_secundare": sec, "scor_incredere_clasificare": incredere,
            "motiv_clasificare": "; ".join(dovezi[top][:4]), "titlu_normalizat": titlu.strip()}
