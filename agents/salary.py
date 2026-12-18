"""AGENT SALARY ANALYST: interpretează salariul din text, îl normalizează în net lunar RON (doar cu estimare marcată) și îl încadrează în benzi.

Reguli: net/brut doar dacă textul o spune explicit; „salariu atractiv” nu e sumă; „negociabil” se marchează separat;
nicio conversie fără `salariu_estimare` (metodă + ipoteze + versiune reguli fiscale).
"""
import re
from .common import fara_diacritice

NUM = re.compile(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?")
ZILE_PE_LUNA = 21  # ipoteză, afișată în estimare


def _nr(s):
    return float(s.replace(".", "").replace(",", "."))


def _interval(t):
    """Returnează (min, max) sau (None, None). Tratează „6 și 8 mii”, „de la X”, „până la X”, „X-Y”."""
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:-|–|si|pana la)\s*(\d+(?:[.,]\d+)?)\s*mii", t)
    if m:
        return float(m.group(1).replace(",", ".")) * 1000, float(m.group(2).replace(",", ".")) * 1000
    nr = [_nr(x) for x in NUM.findall(t)]
    if not nr:
        return None, None
    if re.search(r"\bpana la\b", t) and len(nr) == 1:
        return None, nr[0]
    if re.search(r"\bde la\b", t) and len(nr) == 1:
        return nr[0], None
    if len(nr) == 1:
        return nr[0], nr[0]
    return nr[0], nr[1]


def analizeaza(text, fiscal, config, benzi):
    gol = {"salariu_min_sursa": None, "salariu_max_sursa": None, "moneda": None, "perioada_salariu": None, "tip_salariu": None,
           "salariu_negociabil": False, "salariu_publicat": False, "salariu_net_lunar_min_ron": None, "salariu_net_lunar_max_ron": None,
           "salariu_estimare": None, "banda_salariala_ids": ["nepublicat"], "flag_salariu": [], "salariu_fragment": text}
    if not text:
        return gol
    t = fara_diacritice(text).lower()
    mn, mx = _interval(t)
    if mn is None and mx is None:
        if "negociabil" in t:
            return {**gol, "salariu_negociabil": True, "banda_salariala_ids": ["negociabil"]}
        return gol  # „salariu atractiv” etc.: nu e sumă

    moneda = "EUR" if re.search(r"\beur\b|€|euro", t) else "USD" if re.search(r"\busd\b|\$", t) else "RON"
    perioada = "ora" if re.search(r"(/|\bpe\b|\bper\b)\s*(ora|h|hour)\b", t) else "zi" if re.search(r"(/|\bpe\b|\bper\b)\s*(zi|day)\b", t) else "luna"
    net, brut = bool(re.search(r"\bnet\b", t)), bool(re.search(r"\b(brut|gross)\b", t))
    tip = "necunoscut" if net == brut else ("net" if net else "brut")
    flags = []
    if mn is not None and mx is not None and mn > mx:
        flags.append("min_mai_mare_decat_max")
    r = {**gol, "salariu_min_sursa": mn, "salariu_max_sursa": mx, "moneda": moneda, "perioada_salariu": perioada, "tip_salariu": tip,
         "salariu_negociabil": "negociabil" in t, "salariu_publicat": True, "banda_salariala_ids": []}

    if tip == "necunoscut":
        r["flag_salariu"] = flags
        r["salariu_in_filtre_motiv"] = "net/brut nespecificat: nu se convertește și nu intră în benzi"
        return r

    def lunar_ron(v):
        if v is None:
            return None
        v = v * (config["ore_pe_luna"] if perioada == "ora" else ZILE_PE_LUNA if perioada == "zi" else 1)
        return v * {"RON": 1, "EUR": fiscal["curs_eur_ron"], "USD": fiscal["curs_usd_ron"]}[moneda]

    factor = 1.0 if tip == "net" else (1 - fiscal["cas"] - fiscal["cass"]) * (1 - fiscal["impozit"])
    lo, hi = lunar_ron(mn), lunar_ron(mx)
    lo = None if lo is None else round(lo * factor)
    hi = None if hi is None else round(hi * factor)
    r["salariu_net_lunar_min_ron"], r["salariu_net_lunar_max_ron"] = lo, hi
    metode = []
    if tip == "brut":
        metode.append("brut_la_net")
    if moneda != "RON":
        metode.append(f"curs_{moneda}_RON")
    if perioada != "luna":
        metode.append(f"{perioada}_la_luna")
    if metode:
        ipoteze = list(fiscal["ipoteze"]) if tip == "brut" else []
        if perioada == "ora":
            ipoteze.append(f"{config['ore_pe_luna']} ore pe lună")
        if perioada == "zi":
            ipoteze.append(f"{ZILE_PE_LUNA} zile pe lună")
        if moneda != "RON":
            ipoteze.append(f"curs {moneda}/RON = {fiscal['curs_eur_ron'] if moneda == 'EUR' else fiscal['curs_usd_ron']} ({fiscal['data_curs']})")
        r["salariu_estimare"] = {"metoda": metode, "ipoteze": ipoteze, "versiune_reguli_fiscale": fiscal["versiune"], "status_reguli": fiscal["status"]}

    for v in (lo, hi):
        if v is not None and not (500 <= v <= 100000):
            if "salariu_neplauzibil" not in flags:
                flags.append("salariu_neplauzibil")
    r["flag_salariu"] = flags
    if r["salariu_estimare"] and not config.get("ia_in_filtre_estimari", True):
        return r
    a, b = lo if lo is not None else hi, hi if hi is not None else lo
    for bd in benzi:
        if bd["id"] in ("negociabil", "nepublicat"):
            continue
        sus = bd["max"]
        if (bd["min"] is None or bd["min"] <= b) and (sus is None or a < sus):
            r["banda_salariala_ids"].append(bd["id"])
    return r
