"""AGENT VALIDATOR: decide dacă un anunț e verificat, suspect sau respins. Nu modifică conținutul, doar evaluează și motivează."""
import re
from datetime import date
from .common import fara_diacritice, url_https_valid


def _tipare(lista, text):
    return [p for p in lista if re.search(p, text)]


def valideaza(r, sursa, reguli, config, data_rulare):
    """Returnează {stare_verificare, stare_moderare, motiv_respingere, verificari, expirat_la_sosire}."""
    ver = []
    cv = config["validare"]
    text = fara_diacritice(" ".join(x for x in (r["titlu"], r["descriere_completa"]) if x)).lower()
    blocante, suspecte = [], []

    def v(regula, ok, detaliu=None, tip="suspect"):
        ver.append({"regula": regula, "rezultat": "ok" if ok else tip, **({"detaliu": detaliu} if detaliu else {})})
        if not ok:
            (blocante if tip == "blocant" else suspecte).append(f"{regula}: {detaliu}" if detaliu else regula)

    # ---- blocante (R2, R4, R7): nu se publică ----
    v("url_original_https_valid", url_https_valid(r["url_original"]), r["url_original"], "blocant")
    v("sursa_autorizata", bool(sursa and sursa.get("activ") and sursa.get("stare_juridica") in ("permis", "permis_cu_conditii")), None, "blocant")
    v("are_titlu", bool(r["titlu"]), None, "blocant")
    fr = _tipare(reguli["tipare_frauda"], text)
    v("fara_tipare_de_frauda", not fr, "potrivire: " + ", ".join(fr) if fr else None, "blocant")

    # ---- suspecte: merg la revizuire manuală ----
    pr = _tipare(reguli["tipare_promisiuni_nerealiste"], text)
    v("fara_promisiuni_nerealiste", not pr, ", ".join(pr) if pr else None)
    di = _tipare(reguli["tipare_discriminare"], text)
    v("fara_cerinte_discriminatorii", not di, "de verificat juridic: " + ", ".join(di) if di else None)
    v("salariu_plauzibil", not r.get("flag_salariu"), ", ".join(r.get("flag_salariu") or []) or None)
    v("descriere_suficienta", len(r.get("descriere_completa") or "") >= cv["descriere_min_caractere"], f"{len(r.get('descriere_completa') or '')} caractere")
    v("angajator_sau_contact", bool(r.get("angajator_id") or r.get("angajator_confidential") or r.get("contact_public") or r.get("url_aplicare")), "fără angajator și fără contact")
    v("angajator_identificat", bool(r.get("angajator_nume_afisat")) or r.get("angajator_confidential"), "angajator lipsă")
    v("clasificare_sigura", r.get("categorie_id") is not None and r.get("scor_incredere_clasificare", 0) >= config["clasificare"]["prag_incredere"],
      f"încredere {r.get('scor_incredere_clasificare')}")
    v("extragere_completa", r.get("scor_incredere_extragere", 0) >= 0.75, f"scor {r.get('scor_incredere_extragere')}")
    pub = r.get("data_publicarii")
    if pub:
        zile = (date.fromisoformat(data_rulare) - date.fromisoformat(pub)).days
        v("data_publicarii_plauzibila", 0 <= zile <= cv["vechime_maxima_zile"], f"{zile} zile")

    exp = r.get("data_expirarii_sursa")
    expirat = bool(exp and exp < data_rulare)

    if blocante:
        return {"stare_verificare": "respins", "stare_moderare": "respins", "motiv_respingere": "; ".join(blocante), "verificari": ver, "expirat_la_sosire": expirat}
    if suspecte:
        return {"stare_verificare": "suspect", "stare_moderare": "in_asteptare", "motiv_respingere": None, "verificari": ver,
                "motive_suspect": suspecte, "expirat_la_sosire": expirat}
    return {"stare_verificare": "verificat", "stare_moderare": "auto_aprobat", "motiv_respingere": None, "verificari": ver, "expirat_la_sosire": expirat}
