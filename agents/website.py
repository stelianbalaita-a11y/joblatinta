"""AGENT WEBSITE: transmite către site DOAR datele verificate și publicabile; exportă separat datele panoului de administrare (local, nepublicate).

Publicabil = ciclu activ sau în reverificare + moderare aprobată + verificat + principal în grupul de duplicate + `url_original` valid.
Salariul estimat NU apare ca declarat: fiecare valoare estimată poartă `estimat: true` și ipotezele.
"""
import os, json
from .common import ROOT, load_json, save_json, CONFIG_DIR, DB_DIR

SITE_DATA = os.path.join(ROOT, "site", "data")
ADMIN_DIR = os.path.join(ROOT, "admin")


def _publicabil(a):
    return (a["stare_ciclu"] in ("activ", "posibil_indisponibil") and a["stare_moderare"] in ("auto_aprobat", "aprobat")
            and a["stare_verificare"] == "verificat" and a.get("este_principal_in_grup") and a.get("url_original", "").startswith("https://"))


def _public(a, db, angajatori, surse):
    s = {x["id"]: x for x in surse}
    sal = None
    if a.get("salariu_publicat") or a.get("salariu_negociabil"):
        sal = {"min": a["salariu_min_sursa"], "max": a["salariu_max_sursa"], "moneda": a["moneda"], "perioada": a["perioada_salariu"],
               "tip": a["tip_salariu"], "negociabil": a["salariu_negociabil"]}
    net = None
    if a.get("salariu_net_lunar_min_ron") is not None or a.get("salariu_net_lunar_max_ron") is not None:
        net = {"min": a["salariu_net_lunar_min_ron"], "max": a["salariu_net_lunar_max_ron"], "estimat": bool(a.get("salariu_estimare")),
               "estimare": a.get("salariu_estimare")}
    si_pe = [{"sursa": s[m["sursa_id"]]["nume"], "url": m["url_original"]} for m in db.values()
             if m.get("grup_duplicate_id") and m["grup_duplicate_id"] == a.get("grup_duplicate_id") and m["id"] != a["id"] and m["stare_ciclu"] == "activ"]
    ang = angajatori.get(a.get("angajator_id") or "", {})
    cat = next((c["nume"] for c in load_json(os.path.join(CONFIG_DIR, "taxonomie.json"))["categorii"] if c["id"] == a.get("categorie_id")), None)
    return {"id": a["id"], "titlu": a["titlu"], "angajator": ang.get("nume_afisat") or a.get("angajator_nume_afisat"), "angajator_id": a.get("angajator_id"),
            "categorie_id": a.get("categorie_id"), "categorie": cat, "judet": a.get("judet"), "localitate": a.get("localitate_nume"), "lat": a.get("lat"),
            "lng": a.get("lng"), "tara": a.get("tara"), "mod_lucru": a.get("mod_lucru"), "norma": a.get("norma"), "tip_contract": a.get("tip_contract"),
            "nivel_experienta": a.get("nivel_experienta"), "experienta_ani": a.get("experienta_ani_min"), "studii": a.get("studii"),
            "competente": a.get("competente") or [], "responsabilitati": a.get("descriere_responsabilitati"), "cerinte": a.get("cerinte"),
            "beneficii": a.get("beneficii"), "salariu": sal, "salariu_net": net, "benzi": a.get("banda_salariala_ids") or [],
            "sursa": s[a["sursa_id"]]["nume"], "url_original": a["url_original"], "si_pe": si_pe, "prin_agentie": a.get("prin_agentie"),
            "data_publicarii": a.get("data_publicarii"), "ultima_verificare": (a.get("ultima_verificare") or "")[:10],
            "stare": "in_reverificare" if a["stare_ciclu"] == "posibil_indisponibil" else "activ", "verificat": True}


def exporta_site(db, angajatori, surse, raport):
    publice = [_public(a, db, angajatori, surse) for a in db.values() if _publicabil(a)]
    publice.sort(key=lambda x: x["data_publicarii"] or "", reverse=True)
    tax = load_json(os.path.join(CONFIG_DIR, "taxonomie.json"))
    benzi = load_json(os.path.join(CONFIG_DIR, "benzi_salariale.json"))["benzi"]
    gaz = load_json(os.path.join(CONFIG_DIR, "gazetteer.json"))
    meta = {"actualizat": raport["data"], "numar_anunturi": len(publice), "nota": "Date fictive de demonstrație (proiect de examen)."}
    config = {"categorii": [{"id": c["id"], "nume": c["nume"]} for c in tax["categorii"] if c["activ"]],
              "benzi": [{"id": b["id"], "eticheta": b["eticheta"]} for b in benzi],
              "localitati": [{"nume": l["nume"], "judet": l["judet"], "lat": l["lat"], "lng": l["lng"]} for l in gaz["localitati"]]}
    os.makedirs(SITE_DATA, exist_ok=True)
    save_json(os.path.join(SITE_DATA, "joburi.json"), {"meta": meta, "joburi": publice})
    # .js ca să funcționeze și la deschiderea directă a fișierelor (fără server)
    with open(os.path.join(SITE_DATA, "joburi.js"), "w", encoding="utf-8") as f:
        f.write("// Generat de agentul WEBSITE. Nu edita manual.\n")
        f.write("window.JOBURI = " + json.dumps(publice, ensure_ascii=False) + ";\n")
        f.write("window.META = " + json.dumps(meta, ensure_ascii=False) + ";\n")
        f.write("window.CONFIG = " + json.dumps(config, ensure_ascii=False) + ";\n")
    return len(publice)


def exporta_admin(db, angajatori, surse, istoric, rapoarte, jurnal, config, taxonomie, benzi):
    """Date pentru panoul de administrare. NU se publică pe site: folderul `admin/` rămâne local sau într-un spațiu privat."""
    def scurt(a):
        return {k: a.get(k) for k in ("id", "titlu", "angajator_nume_afisat", "sursa_id", "url_original", "categorie_id", "judet", "localitate_nume", "stare_ciclu",
                                      "stare_verificare", "stare_moderare", "motiv_respingere", "este_principal_in_grup", "grup_duplicate_id", "duplicat_tip",
                                      "duplicat_scor", "tip_salariu", "salariu_text", "verificari", "motive_suspect", "ultima_verificare", "prima_colectare",
                                      "verificari_esuate_consecutive", "scor_incredere_clasificare", "motiv_clasificare", "decizie_admin")}
    admin = {"anunturi": [scurt(a) for a in db.values()], "angajatori": list(angajatori.values()), "surse": surse,
             "istoric": istoric[-400:], "rapoarte": rapoarte, "jurnal": jurnal[-400:], "config": config, "taxonomie": taxonomie["categorii"], "benzi": benzi}
    os.makedirs(ADMIN_DIR, exist_ok=True)
    with open(os.path.join(ADMIN_DIR, "data.js"), "w", encoding="utf-8") as f:
        f.write("// Generat de agentul WEBSITE pentru panoul local de administrare. NU publica acest fișier.\n")
        f.write("window.ADMIN = " + json.dumps(admin, ensure_ascii=False) + ";\n")
