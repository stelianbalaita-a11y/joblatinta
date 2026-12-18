"""AGENT DATA EXTRACTOR: transformă anunțul brut în câmpurile din schema canonică.

Regula de bază: ce nu apare în sursă rămâne None. Fiecare valoare dedusă are `provenienta` și `fragment` în `meta_campuri`.
Datele de contact se iau DOAR din câmpurile de contact ale sursei, niciodată din textul liber (R4).
"""
import re
from .common import norm, curata_html, fara_diacritice, raspuns

COMPETENTE = {"python": "Python", "sql": "SQL", "git": "Git", "java": "Java", "javascript": "JavaScript", "excel": "Excel", "docker": "Docker",
              "linux": "Linux", "limba engleza": "Limba engleză", "limba germana": "Limba germană", "permis c+e": "Permis C+E",
              "permis categoria b": "Permis categoria B", "atestat transport": "Atestat transport marfă", "aviz de libera practica": "Aviz liberă practică",
              "devops": "DevOps", "comunicare": "Comunicare"}
STUDII = [("postliceal", "postliceala"), ("scoala profesionala", "profesionala"), ("gimnaziu", "gimnaziu"), ("liceu", "liceu"), ("studii medii", "liceu"),
          ("master", "master"), ("studii superioare", "superioare"), ("licenta", "superioare"), ("facultate", "superioare")]
EMAIL = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def _contract(t):
    n = norm(t)
    if not n:
        return None
    if "nedeterminat" in n:
        return "cim_nedeterminat"
    if "determinat" in n:
        return "cim_determinat"
    if "colaborare" in n or "pfa" in n:
        return "pfa_colaborare"
    if "intern" in n:
        return "internship"
    return None


def _norma(t):
    n = norm(t)
    if not n:
        return None
    if "part" in n:
        return "part_time"
    if "full" in n:
        return "full_time"
    if "colaborare" in n:
        return "colaborare"
    return None


def _mod(t):
    n = norm(t)
    if not n:
        return None
    for cheie, val in (("remote", "remote"), ("hibrid", "hibrid"), ("sediu", "sediu"), ("birou", "sediu")):
        if cheie in n:
            return val
    return None


def _data(t):
    return t[:10] if t and re.match(r"\d{4}-\d{2}-\d{2}", t) else None


def extrage_experienta(titlu, text):
    """Returnează (ani, nivel, meta). Nu completează dacă textul nu spune nimic."""
    n = fara_diacritice(text).lower()
    nt = norm(titlu)
    m = re.search(r"(?:minim(?:um)?|min\.?)\s*(\d+)\s*ani", n) or re.search(r"(\d+)\s*ani?\s*(?:de\s*)?experien", n)
    ani, frag = None, None
    if m:
        ani, frag = int(m.group(1)), m.group(0)
    elif re.search(r"fara experien|nu cerem experien|invatam noi", n):
        ani, frag = 0, re.search(r"fara experien\w*|nu cerem experien\w*|invatam noi", n).group(0)
    else:
        m1 = re.search(r"(\d+)\s*an\s*(?:de\s*)?experien", n)
        if m1:
            ani, frag = int(m1.group(1)), m1.group(0)
    nivel, meta = None, {}
    if "junior" in nt.split():
        nivel, meta = "junior", {"provenienta": "dedus", "fragment": "junior (în titlu)"}
    elif "senior" in nt.split():
        nivel, meta = "senior", {"provenienta": "dedus", "fragment": "senior (în titlu)"}
    elif ani is not None:
        nivel = "fara_experienta" if ani == 0 else "junior" if ani == 1 else "mid" if ani <= 4 else "senior"
        meta = {"provenienta": "dedus", "fragment": frag, "nota": "ani de experiență → nivel (0 / 1 / 2–4 / 5+)"}
    return ani, frag, nivel, meta


def extrage_studii(text):
    n = fara_diacritice(text).lower()
    gasite = [(n.find(k), v, k) for k, v in STUDII if k in n]
    if not gasite:
        return None, None
    poz, val, k = min(gasite)  # prima menționată = cerința minimă declarată
    return val, k


def extrage_competente(text):
    n = norm(text)
    return [nume for k, nume in COMPETENTE.items() if f" {k} " in f" {n} "]


def limba(text):
    n = norm(text).split()
    ro = sum(w in n for w in ("si", "de", "cu", "pentru", "la", "in", "vei", "experienta"))
    en = sum(w in n for w in ("the", "and", "with", "for", "you", "will", "experience"))
    return "en" if en > ro else "ro"


def _salariu_din_structurat(smin, smax, cur, tip, perioada):
    if smin in (None, "") and smax in (None, ""):
        return None
    a = smin if smin not in (None, "") else smax
    b = smax if smax not in (None, "") else smin
    tip_ro = {"net": "net", "gross": "brut", "brut": "brut"}.get(str(tip).lower(), "")
    per = {"month": "lună", "hour": "oră", "day": "zi"}.get(str(perioada).lower(), "lună")
    return f"{a}-{b} {cur} {tip_ro} / {per}".replace("  ", " ")


def extrage(brut, tip_sursa):
    """Un anunț brut -> câmpuri canonice. `tip_sursa`: angajator / agentie / agregator."""
    f, d = brut["format"], brut["date"]
    if f == "json":
        r = dict(titlu=d["titlu"], angajator=d.get("angajator"), cui=d.get("cui"), locatie=d.get("locatie"), salariu=d.get("salariu") or None,
                 resp=d.get("descriere"), cerinte=d.get("cerinte") or None, beneficii=d.get("beneficii") or None,
                 contract=d.get("tip_contract"), norma=d.get("norma"), mod=d.get("mod_lucru"), pub=d.get("publicat"), expira=d.get("expira"),
                 email=d.get("contact_email"), aplicare=d.get("aplicare_url"))
    elif f == "xml":
        loc = ", ".join(x for x in (d.get("city"), ("jud. " + d["county"]) if d.get("county") else None) if x)
        r = dict(titlu=d["title"], angajator=d.get("company"), cui=None, locatie=loc or None,
                 salariu=_salariu_din_structurat(d.get("salary_min"), d.get("salary_max"), d.get("currency"), d.get("salary_type"), d.get("period")),
                 resp=d.get("description"), cerinte=d.get("requirements") or None, beneficii=None, contract=None, norma=None, mod=None,
                 pub=d.get("date"), expira=None, email=d.get("contact"), aplicare=d.get("url"))
    else:  # jsonld
        adr = (d.get("jobLocation") or {}).get("address") or {}
        loc = ", ".join(x for x in (adr.get("addressLocality"), ("jud. " + adr["addressRegion"]) if adr.get("addressRegion") else None) if x)
        desc = curata_html(d.get("description", ""))
        sal = None
        bs = d.get("baseSalary")
        if bs:
            v = bs["value"]
            mn, mx = v.get("minValue"), v.get("maxValue")
            m = re.search(r"(?i)salariu\s*[:\-]?\s*(net|brut)", desc)  # net/brut doar dacă textul o spune explicit
            sal = f"{mn}-{mx} {bs['currency']} {m.group(1).lower() if m else ''} / lună".replace("  ", " ")
        r = dict(titlu=d["title"], angajator=(d.get("hiringOrganization") or {}).get("name"), cui=None, locatie=loc or None, salariu=sal,
                 resp=desc, cerinte=None, beneficii=None, contract=None, norma=d.get("employmentType"), mod=None, pub=d.get("datePosted"),
                 expira=d.get("validThrough"), email=None, aplicare=d.get("url"))

    resp = curata_html(r["resp"] or "") or None
    cerinte = curata_html(r["cerinte"] or "") or None
    beneficii = curata_html(r["beneficii"] or "") or None
    completa = " ".join(x for x in (resp, cerinte, beneficii) if x)
    meta = {}

    def pune(camp, val, prov, frag=None, nota=None):
        meta[camp] = {"provenienta": prov if val is not None else "absent"}
        if val is not None and frag:
            meta[camp]["fragment"] = frag
        if nota:
            meta[camp]["nota"] = nota
        return val

    ani, frag_ani, nivel, meta_nivel = extrage_experienta(r["titlu"], completa)
    studii, frag_st = extrage_studii(cerinte or completa)
    email = r["email"] if r["email"] and EMAIL.match(r["email"]) else None
    contact = {"email": email, "telefon": None, "persoana": None} if email else None
    a = {
        "titlu": r["titlu"].strip(),
        "angajator_nume_afisat": (r["angajator"] or "").strip() or None,
        "cui_declarat": r["cui"],
        "locatie_text": r["locatie"],
        "salariu_text": r["salariu"],
        "descriere_responsabilitati": resp, "cerinte": cerinte, "beneficii": beneficii, "descriere_completa": completa,
        "tip_contract": pune("tip_contract", _contract(r["contract"]), "extras", r["contract"]),
        "norma": pune("norma", _norma(r["norma"]), "extras", r["norma"]),
        "mod_lucru": pune("mod_lucru", _mod(r["mod"]), "extras", r["mod"]),
        "experienta_ani_min": pune("experienta_ani_min", ani, "extras", frag_ani),
        "nivel_experienta": nivel,
        "studii": pune("studii", studii, "extras", frag_st),
        "competente": extrage_competente(r["titlu"] + " " + completa),
        "limba_anunt": limba(completa),
        "data_publicarii": _data(r["pub"]), "data_expirarii_sursa": _data(r["expira"]),
        "modalitate_aplicare": "formular_angajator" if r["aplicare"] else None, "url_aplicare": r["aplicare"],
        "contact_public": contact,
        "prin_agentie": True if tip_sursa == "agentie" else (False if tip_sursa == "angajator" else None),
    }
    meta["nivel_experienta"] = meta_nivel or {"provenienta": "absent"}
    a["meta_campuri"] = meta
    prezente = sum(bool(a[k]) for k in ("titlu", "angajator_nume_afisat", "locatie_text", "descriere_responsabilitati"))
    a["scor_incredere_extragere"] = round(prezente / 4, 2)
    return a
