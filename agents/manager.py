"""JOBLATINTA MANAGER: agentul principal. Planifică o rulare, coordonează subagenții, gestionează erorile, previne duplicatele,
păstrează istoricul și generează raportul zilnic. Nu colectează, nu clasifică și nu scrie anunțuri direct (singurul scriitor e DATABASE)."""
import os, time, json
from .common import (ROOT, DATA_DIR, DB_DIR, cfg, load_json, save_json, zi_rulare, acum, anunt_id, url_canonic, Jurnal, EroareAgent)
from . import collector, extractor, salary, geolocation, classifier, company, duplicates, validator, monitor, website
from .database import Baza

STARI_MONITOR = {"expirat": "expirat", "ocupat": "ocupat", "retras": "retras", "posibil_indisponibil": "posibil_indisponibil", "reactivat": "activ"}


class Manager:
    def __init__(self):
        self.config = cfg("config")
        self.surse = cfg("surse")["surse"]
        self.fiscal, self.reguli = cfg("reguli_fiscale"), cfg("validare")
        self.taxonomie, self.benzi = cfg("taxonomie"), cfg("benzi_salariale")["benzi"]
        self.prioritati = {s["id"]: s.get("prioritate_dedup", 0) for s in self.surse}
        self.surse_idx = {s["id"]: s for s in self.surse}

    # ------------------------------------------------------------------ o rulare
    def ruleaza(self, ziua, forteaza=False):
        data = zi_rulare(self.config, ziua)
        ts, rid = acum(data), f"{data}#zilnica"
        lock = os.path.join(DATA_DIR, ".lock")
        os.makedirs(DATA_DIR, exist_ok=True)
        if os.path.exists(lock) and not forteaza:
            raise EroareAgent("RULARE_ACTIVA", "O altă rulare este în desfășurare (data/.lock). Folosește --forteaza doar dacă e blocată.")
        open(lock, "w").write(rid)
        t0 = time.time()
        jurnal = Jurnal(rid)
        try:
            return self._ruleaza(ziua, data, ts, rid, jurnal, t0)
        finally:
            jurnal.salveaza()
            if os.path.exists(lock):
                os.remove(lock)

    def _ruleaza(self, ziua, data, ts, rid, jurnal, t0):
        baza = Baza()
        cnt = {k: 0 for k in ("brute", "noi", "noi_publicate", "noi_in_asteptare", "noi_respinse", "modificate", "modificari_salariu", "neschimbate",
                              "duplicate_legate", "posibile_duplicate", "expirate_la_sosire", "in_revizuire_manuala")}
        detalii = {"modificari": [], "respinse": [], "in_asteptare": [], "eroare": []}
        decizii = baza.aplica_decizii_admin(rid, ts)

        # ---- Faza A: colectare (doar surse autorizate, R7)
        brute, vazute, status = collector.colecteaza(self.surse, ziua, self.config, jurnal, baza.amprente())
        cnt["brute"] = len(brute)

        # ---- Faza B/C: procesare pe anunț; o eroare pe un anunț nu oprește rularea
        lot = []
        for b in brute:
            sursa = self.surse_idx[b["sursa_id"]]
            try:
                lot.append(self._proceseaza(b, sursa, data, baza.angajatori))
            except Exception as e:  # PARSE_FAILED: merge în revizuire manuală
                cnt["in_revizuire_manuala"] += 1
                jurnal.scrie("MANAGER", "eroare", "PARSE_FAILED", f"{b['sursa_id']}/{b['id_extern']}: {type(e).__name__}: {e}")
                detalii["eroare"].append({"sursa": b["sursa_id"], "id_extern": b["id_extern"], "eroare": f"{type(e).__name__}: {e}"})
        # pragul de erori pe sursă: dacă sursa produce prea multe erori, alertă
        for sid in {x["sursa_id"] for x in brute}:
            nb = sum(1 for x in brute if x["sursa_id"] == sid)
            ne = sum(1 for e in detalii["eroare"] if e["sursa"] == sid)
            if nb and 100 * ne / nb > self.config["erori"]["prag_erori_sursa_procent"]:
                jurnal.scrie("MANAGER", "eroare", "PRAG_ERORI_SURSA", f"{sid}: {ne}/{nb} anunțuri cu eroare")

        # ---- duplicate (înainte de scriere): se compară cu baza existentă și între ele
        de_setat = duplicates.grupeaza(lot, baza.anunturi, self.prioritati, self.config)

        # ---- Faza D: DATABASE (singurul scriitor)
        noi_ids = []
        for r in lot:
            actiune, schimb = baza.upsert(r, rid, ts)
            if r.get("duplicat_tip") == "cross_sursa":
                cnt["duplicate_legate"] += 1
            if r.get("duplicat_tip") == "posibil_duplicat":
                cnt["posibile_duplicate"] += 1
            if actiune == "nou":
                cnt["noi"] += 1
                noi_ids.append(r["id"])
                if r.get("expirat_la_sosire"):
                    cnt["expirate_la_sosire"] += 1
                if r["stare_verificare"] == "respins":
                    cnt["noi_respinse"] += 1
                    detalii["respinse"].append({"id": r["id"], "titlu": r["titlu"], "motiv": r["motiv_respingere"]})
                elif r["stare_verificare"] == "suspect":
                    cnt["noi_in_asteptare"] += 1
                    detalii["in_asteptare"].append({"id": r["id"], "titlu": r["titlu"], "motive": r.get("motive_suspect")})
            elif actiune == "modificat":
                cnt["modificate"] += 1
                detalii["modificari"].append({"id": r["id"], "titlu": r["titlu"], "campuri": schimb})
                if any(c in schimb for c in ("salariu_min_sursa", "salariu_max_sursa", "tip_salariu")):
                    cnt["modificari_salariu"] += 1
            else:
                cnt["neschimbate"] += 1
        for aid, gid in de_setat.items():
            baza.seteaza_stare(aid, "grup_duplicate_id", gid, "DUPLICATE_CHECKER", rid, "legat de duplicat", ts)

        # ---- Faza E: MONITOR (decizii aplicate de DATABASE)
        ev = monitor.monitorizeaza(baza.anunturi, self.surse, vazute, status, ziua, data, self.config)
        mon = {}
        for e in ev:
            mon[e["rezultat"]] = mon.get(e["rezultat"], 0) + 1
            a = baza.anunturi[e["id"]]
            a["ultima_verificare_zi"] = data
            a["ultima_verificare"] = ts
            rez = e["rezultat"]
            if rez in ("prezent", "reactivat"):
                a["ultima_verificare_reusita"] = ts
                a["verificari_esuate_consecutive"], a["prima_verificare_esuata"] = 0, None
            elif rez in ("eroare_temporara", "posibil_indisponibil") or (rez in ("expirat",) and "esecuri" in e):
                a["verificari_esuate_consecutive"], a["prima_verificare_esuata"] = e["esecuri"], e["prima_esec"]
            if rez in STARI_MONITOR:
                baza.seteaza_stare(e["id"], "stare_ciclu", STARI_MONITOR[rez], "MONITOR", rid, json.dumps(e["dovada"], ensure_ascii=False), ts)
            if rez == "sursa_indisponibila":
                jurnal.scrie("MONITOR", "avertisment", "SOURCE_UNREACHABLE", f"{e['sursa_id']}: fără schimbări de stare (R9)", e["id"])

        # ---- principalul fiecărui grup de duplicate + retenție
        for aid in duplicates.recalculeaza_principali(baza.anunturi, self.prioritati):
            a = baza.anunturi[aid]
            baza.istoric.append({"anunt_id": aid, "camp": "este_principal_in_grup", "valoare_veche": None, "valoare_noua": a["este_principal_in_grup"],
                                 "agent": "DUPLICATE_CHECKER", "rulare_id": rid, "motiv": "recalculare principal", "timestamp": ts})
        arhivate, eligibile = baza.aplica_retentie(data, self.config, rid, ts)
        baza.salveaza()

        # ---- publicare
        cnt["noi_publicate"] = sum(1 for i in noi_ids if website._publicabil(baza.anunturi[i]))
        raport = self._raport(ziua, data, rid, t0, cnt, mon, status, decizii, arhivate, eligibile, baza, jurnal, detalii)
        n_publice = website.exporta_site(baza.anunturi, baza.angajatori, self.surse, raport)
        raport["anunturi_publice"] = n_publice
        self._salveaza_raport(raport)
        website.exporta_admin(baza.anunturi, baza.angajatori, self.surse, baza.istoric, self._toate_rapoartele(), jurnal.intrari + self._jurnal_vechi(jurnal),
                              self.config, self.taxonomie, self.benzi)
        return raport

    # ------------------------------------------------------------------ pipeline pe un anunț
    def _proceseaza(self, b, sursa, data, angajatori):
        e = extractor.extrage(b, sursa["tip"])
        sal = salary.analizeaza(e["salariu_text"], self.fiscal, self.config["salarii"], self.benzi)
        geo = geolocation.localizeaza(e["locatie_text"])
        cls = classifier.clasifica(e["titlu"], e["descriere_completa"], self.taxonomie, self.config["clasificare"]["prag_incredere"])
        ang_id, ang_nou, conf = company.potriveste(e["angajator_nume_afisat"], e["cui_declarat"], angajatori)
        e["meta_campuri"]["judet"] = {"provenienta": geo["judet_provenienta"] or "absent", **({"nota": geo["geo_nota"]} if geo["geo_nota"] else {})}
        r = {"id": anunt_id(b["sursa_id"], b["id_extern"]), "sursa_id": b["sursa_id"], "id_extern": b["id_extern"], "url_original": b["url_original"],
             "url_canonic": b["url_canonic"], "amprenta_continut": b["amprenta"], **e, **sal, **cls,
             "tara": geo["tara"], "judet": geo["judet"], "localitate_nume": geo["localitate_nume"], "lat": geo["lat"], "lng": geo["lng"],
             "precizie_geo": geo["precizie_geo"], "geo_nota": geo["geo_nota"],
             "angajator_id": ang_id, "angajator_confidential": conf}
        r.update({k: v for k, v in validator.valideaza(r, sursa, self.reguli, self.config, data).items()})
        r.setdefault("duplicat_tip", "distinct")
        return r

    # ------------------------------------------------------------------ rapoarte
    def _raport(self, ziua, data, rid, t0, cnt, mon, status, decizii, arhivate, eligibile, baza, jurnal, detalii):
        activ = [a for a in baza.anunturi.values() if a["stare_ciclu"] in ("activ", "posibil_indisponibil")]
        pub = [a for a in activ if website._publicabil(a)]
        sal = [a for a in pub if a.get("salariu_publicat")]
        pct = lambda n, d: round(100 * n / d, 1) if d else None
        erori = {}
        for i in jurnal.intrari:
            if i["nivel"] in ("eroare", "avertisment"):
                erori.setdefault(i["agent"], []).append(f"{i['cod']}: {i['mesaj']}")
        stari = {}
        for a in baza.anunturi.values():
            stari[a["stare_ciclu"]] = stari.get(a["stare_ciclu"], 0) + 1
        statuses = {s: x["stare"] for s, x in status.items()}
        grav = any(x["stare"] in ("eroare",) for x in status.values())
        return {"rulare_id": rid, "ziua": ziua, "data": data, "durata_secunde": round(time.time() - t0, 2),
                "status": "PARȚIAL" if grav or detalii["eroare"] else "OK", "surse": status, "rezultate": cnt,
                "monitor": mon, "decizii_admin_aplicate": decizii, "arhivate": arhivate, "eligibile_stergere": eligibile,
                "totaluri": {"in_baza": len(baza.anunturi), "active": len(activ), "publice": len(pub), "pe_stari": stari},
                "calitate": {"pct_salariu_publicat": pct(len(sal), len(pub)),
                             "pct_net": pct(sum(a["tip_salariu"] == "net" for a in sal), len(sal)),
                             "pct_brut": pct(sum(a["tip_salariu"] == "brut" for a in sal), len(sal)),
                             "pct_net_brut_necunoscut": pct(sum(a["tip_salariu"] == "necunoscut" for a in sal), len(sal)),
                             "pct_localitate_precisa": pct(sum(a.get("precizie_geo") == "localitate" for a in pub), len(pub)),
                             "incredere_medie_clasificare": round(sum(a["scor_incredere_clasificare"] for a in pub) / len(pub), 2) if pub else None},
                "erori_pe_agent": erori, "detalii": detalii, "statuses_surse": statuses}

    def _salveaza_raport(self, r):
        d = os.path.join(DATA_DIR, "rapoarte")
        nume = f"rulare-{r['data']}"
        n = 1
        while os.path.exists(os.path.join(d, nume + ".json")):  # o re-rulare în aceeași zi nu șterge raportul inițial
            n += 1
            nume = f"rulare-{r['data']}-r{n}"
        save_json(os.path.join(d, nume + ".json"), r)
        open(os.path.join(d, nume + ".md"), "w", encoding="utf-8").write(raport_md(r))

    def _toate_rapoartele(self):
        d = os.path.join(DATA_DIR, "rapoarte")
        return [load_json(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith(".json")] if os.path.isdir(d) else []

    def _jurnal_vechi(self, jurnal):
        p = os.path.join(DATA_DIR, "jurnal.jsonl")
        if not os.path.exists(p):
            return []
        return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]


def raport_md(r):
    c, m, q = r["rezultate"], r["monitor"], r["calitate"]
    s = [f"# Raport de rulare {r['data']} (ziua {r['ziua']}): {r['status']}", "",
         "## Surse"] + [f"- **{k}**: {v['stare']}" + (f" ({v.get('cod') or v.get('mesaj')})" if v["stare"] != "ok" else f", {v['in_feed']} în feed, {v['noi_sau_modificate']} noi sau modificate") for k, v in r["surse"].items()]
    s += ["", "## Rezultate", f"- Anunțuri brute procesate: {c['brute']}", f"- Noi: {c['noi']} (publicate: {c['noi_publicate']}, în așteptare: {c['noi_in_asteptare']}, respinse: {c['noi_respinse']}, expirate la sosire: {c['expirate_la_sosire']})",
          f"- Modificate: {c['modificate']} (salariu: {c['modificari_salariu']})", f"- Duplicate legate: {c['duplicate_legate']}, posibile duplicate: {c['posibile_duplicate']}",
          f"- În revizuire manuală (erori de procesare): {c['in_revizuire_manuala']}", "", "## Monitorizare"]
    s += [f"- {k}: {v}" for k, v in sorted(m.items())] or ["- nimic de raportat"]
    s += ["", "## Totaluri", f"- În bază: {r['totaluri']['in_baza']}, active: {r['totaluri']['active']}, **publice: {r['totaluri']['publice']}**",
          "", "## Calitate", f"- Salariu publicat: {q['pct_salariu_publicat']}% (net {q['pct_net']}%, brut {q['pct_brut']}%, net/brut nespecificat {q['pct_net_brut_necunoscut']}%)",
          f"- Localitate precisă: {q['pct_localitate_precisa']}%", f"- Încredere medie clasificare: {q['incredere_medie_clasificare']}"]
    if r["erori_pe_agent"]:
        s += ["", "## Erori și avertismente"] + [f"- {a}: {x}" for a, l in r["erori_pe_agent"].items() for x in l]
    return "\n".join(s) + "\n"
