"""AGENT GEOLOCATION: identifică județul, localitatea și coordonatele. Nu ghicește județul pentru localități ambigue."""
import re
from .common import norm, load_json, CONFIG_DIR
import os

_G = None


def _gaz():
    global _G
    if _G is None:
        g = load_json(os.path.join(CONFIG_DIR, "gazetteer.json"))
        idx = {}
        for l in g["localitati"]:
            for nume in [l["nume"]] + l.get("aliase", []):
                idx.setdefault(norm(nume), []).append(l)
        _G = {"idx": idx, "judete": {norm(v): v for v in g["judete"].values()}, "ambigue": {norm(a["nume"]): a for a in g["ambigue"]},
              "toate": g["localitati"]}
    return _G


def localizeaza(text):
    gol = {"tara": "RO", "judet": None, "localitate_nume": None, "lat": None, "lng": None, "precizie_geo": "necunoscuta", "remote_locatie": False,
           "judet_provenienta": None, "geo_nota": None}
    if not text:
        return gol
    g = _gaz()
    n = norm(text)
    if n in ("remote", "de acasa", "work from home"):
        return {**gol, "remote_locatie": True, "precizie_geo": "tara"}
    parti = [p.strip() for p in re.split(r"[,;|]", text) if p.strip()]
    judet_dat, loc_txt = None, None
    for p in parti:
        m = re.match(r"(?i)jud(?:\.|et(?:ul)?)?\s*(.+)", p)
        if m:
            judet_dat = g["judete"].get(norm(m.group(1)))
        elif loc_txt is None:
            loc_txt = p
    if loc_txt is None:
        return {**gol, "judet": judet_dat, "precizie_geo": "judet" if judet_dat else "necunoscuta"}
    k = norm(loc_txt)
    if k in g["ambigue"]:
        cand = g["ambigue"][k]["candidati"]
        if judet_dat in cand:
            return {**gol, "judet": judet_dat, "localitate_nume": loc_txt, "precizie_geo": "judet", "judet_provenienta": "extras",
                    "geo_nota": "localitate ambiguă, județ dat în text; coordonate necunoscute"}
        return {**gol, "localitate_nume": loc_txt, "precizie_geo": "localitate_ambigua", "judet_provenienta": None,
                "geo_nota": f"„{loc_txt}” există în mai multe județe ({', '.join(cand)}); județul nu se ghicește"}
    gasite = g["idx"].get(k, [])
    if judet_dat:
        gasite = [x for x in gasite if x["judet"] == judet_dat] or gasite
    if len(gasite) == 1:
        l = gasite[0]
        return {**gol, "judet": l["judet"], "localitate_nume": l["nume"], "lat": l["lat"], "lng": l["lng"], "precizie_geo": "localitate",
                "judet_provenienta": "extras" if judet_dat else "dedus",
                "geo_nota": None if judet_dat else f"județ dedus din localitate unică în nomenclator: {l['nume']} → {l['judet']}"}
    if len(gasite) > 1:
        return {**gol, "localitate_nume": loc_txt, "precizie_geo": "localitate_ambigua", "geo_nota": "mai multe potriviri în nomenclator"}
    return {**gol, "judet": judet_dat, "localitate_nume": loc_txt, "precizie_geo": "judet" if judet_dat else "necunoscuta",
            "judet_provenienta": "extras" if judet_dat else None, "geo_nota": "localitate negăsită în nomenclator"}
