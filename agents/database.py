"""AGENT DATABASE: singurul agent care scrie în baza de date. Upsert idempotent, istoric append-only, corecțiile adminului protejate,
retenție fără ștergere fizică. Stocare: JSON (data/db/); structura e pregătită pentru migrare la PostgreSQL (vezi docs/ARHITECTURA.md)."""
import os
from .common import DB_DIR, DATA_DIR, load_json, save_json, anunt_id

CAMPURI_URMARITE = ["titlu", "angajator_nume_afisat", "descriere_responsabilitati", "cerinte", "beneficii", "salariu_min_sursa", "salariu_max_sursa",
                    "moneda", "perioada_salariu", "tip_salariu", "salariu_negociabil", "judet", "localitate_nume", "mod_lucru", "norma", "tip_contract",
                    "categorie_id", "nivel_experienta", "experienta_ani_min", "studii", "data_expirarii_sursa", "stare_ciclu", "stare_verificare",
                    "stare_moderare", "grup_duplicate_id", "este_principal_in_grup"]


class Baza:
    def __init__(self):
        self.anunturi = load_json(os.path.join(DB_DIR, "anunturi.json"), {})
        self.angajatori = load_json(os.path.join(DB_DIR, "angajatori.json"), {})
        self.istoric = load_json(os.path.join(DB_DIR, "istoric.json"), [])
        self.decizii_aplicate = load_json(os.path.join(DB_DIR, "decizii_aplicate.json"), [])

    def salveaza(self):
        save_json(os.path.join(DB_DIR, "anunturi.json"), self.anunturi)
        save_json(os.path.join(DB_DIR, "angajatori.json"), self.angajatori)
        save_json(os.path.join(DB_DIR, "istoric.json"), self.istoric)
        save_json(os.path.join(DB_DIR, "decizii_aplicate.json"), self.decizii_aplicate)

    def amprente(self):
        return {(a["sursa_id"], a["id_extern"]): a["amprenta_continut"] for a in self.anunturi.values()}

    def _istorie(self, aid, camp, vechi, nou, agent, rulare, motiv, ts):
        self.istoric.append({"anunt_id": aid, "camp": camp, "valoare_veche": vechi, "valoare_noua": nou, "agent": agent, "rulare_id": rulare, "motiv": motiv, "timestamp": ts})

    def upsert(self, r, rulare, ts):
        """Returnează (actiune, schimbari) cu actiune în {nou, modificat, neschimbat}."""
        aid = r["id"]
        if aid not in self.anunturi:
            r.update(prima_colectare=ts, ultima_verificare=ts, ultima_verificare_reusita=ts, ultima_modificare=ts, verificari_esuate_consecutive=0,
                     prima_verificare_esuata=None, stare_ciclu="expirat" if r.get("expirat_la_sosire") else "activ", ciclu_schimbat_la=ts[:10],
                     campuri_admin=[], versiune=1, este_principal_in_grup=True)
            self.anunturi[aid] = r
            self._istorie(aid, "creat", None, r["stare_ciclu"], "DATABASE", rulare, "anunț nou", ts)
            return "nou", ["creat"]
        v = self.anunturi[aid]
        protejate = set(v.get("campuri_admin", []))
        schimbari = []
        for camp in CAMPURI_URMARITE:
            if camp in protejate or camp not in r:
                continue
            if camp in ("stare_ciclu", "este_principal_in_grup", "grup_duplicate_id"):
                continue  # le gestionează MONITOR / DUPLICATE CHECKER prin metode dedicate
            if camp in ("stare_verificare", "stare_moderare") and v.get("decizie_admin"):
                continue  # decizia adminului rămâne
            if v.get(camp) != r[camp]:
                self._istorie(aid, camp, v.get(camp), r[camp], "DATABASE", rulare, "modificare la sursă", ts)
                schimbari.append(camp)
        for k, val in r.items():
            if k in protejate or k in ("id", "prima_colectare", "stare_ciclu", "ciclu_schimbat_la", "campuri_admin", "versiune", "grup_duplicate_id",
                                       "este_principal_in_grup", "verificari_esuate_consecutive", "prima_verificare_esuata", "decizie_admin"):
                continue
            if k in ("stare_verificare", "stare_moderare") and v.get("decizie_admin"):
                continue
            v[k] = val
        if r.get("grup_duplicate_id") and r["grup_duplicate_id"] != v.get("grup_duplicate_id"):
            self._istorie(aid, "grup_duplicate_id", v.get("grup_duplicate_id"), r["grup_duplicate_id"], "DUPLICATE_CHECKER", rulare, "legat de duplicat", ts)
            v["grup_duplicate_id"] = r["grup_duplicate_id"]
        v["ultima_verificare"] = v["ultima_verificare_reusita"] = ts
        if schimbari:
            v["ultima_modificare"] = ts
            v["versiune"] += 1
        return ("modificat" if schimbari else "neschimbat"), schimbari

    def seteaza_stare(self, aid, camp, nou, agent, rulare, motiv, ts):
        a = self.anunturi[aid]
        if a.get(camp) != nou:
            self._istorie(aid, camp, a.get(camp), nou, agent, rulare, motiv, ts)
            a[camp] = nou
            if camp == "stare_ciclu":
                a["ciclu_schimbat_la"] = ts[:10]
            return True
        return False

    def aplica_decizii_admin(self, rulare, ts):
        """Citește data/decizii_admin.json (exportat din panoul de administrare). Fiecare decizie se aplică o singură dată."""
        d = load_json(os.path.join(DATA_DIR, "decizii_admin.json"), {"decizii": []})
        aplicate = 0
        for x in d["decizii"]:
            cheie = f"{x['id']}|{x.get('data')}|{x['actiune']}"
            if cheie in self.decizii_aplicate or x["id"] not in self.anunturi:
                continue
            a = self.anunturi[x["id"]]
            if x["actiune"] == "aprobat":
                self.seteaza_stare(x["id"], "stare_moderare", "aprobat", "ADMIN", rulare, x.get("motiv") or "aprobat manual", ts)
                self.seteaza_stare(x["id"], "stare_verificare", "verificat", "ADMIN", rulare, "verificat manual", ts)
                a["decizie_admin"] = "aprobat"
            elif x["actiune"] == "respins":
                self.seteaza_stare(x["id"], "stare_moderare", "respins", "ADMIN", rulare, x.get("motiv") or "respins manual", ts)
                a["motiv_respingere"] = x.get("motiv") or "respins manual"
                a["decizie_admin"] = "respins"
            for camp, val in (x.get("corectii") or {}).items():
                self._istorie(x["id"], camp, a.get(camp), val, "ADMIN", rulare, "corecție manuală", ts)
                a[camp] = val
                a.setdefault("campuri_admin", [])
                if camp not in a["campuri_admin"]:
                    a["campuri_admin"].append(camp)
                a.setdefault("meta_campuri", {})[camp] = {"provenienta": "corectat_admin"}
            self.decizii_aplicate.append(cheie)
            aplicate += 1
        return aplicate

    def aplica_retentie(self, data_rulare, config, rulare, ts):
        """Arhivează după N zile. NU șterge fizic nimic: doar marchează `eligibil_stergere`."""
        from datetime import date
        ret = config["retentie"]
        arhivate = eligibile = 0
        for a in self.anunturi.values():
            ani = (date.fromisoformat(data_rulare) - date.fromisoformat(a["ciclu_schimbat_la"])).days
            if a["stare_ciclu"] in ("expirat", "retras", "ocupat") and ani >= ret["arhivare_dupa_zile"]:
                self.seteaza_stare(a["id"], "stare_ciclu", "arhivat", "DATABASE", rulare, f"retenție: {ani} zile", ts)
                arhivate += 1
            if a["stare_ciclu"] == "arhivat" and ani >= ret["eligibil_stergere_dupa_luni"] * 30 and not a.get("eligibil_stergere"):
                a["eligibil_stergere"] = True
                eligibile += 1
            if a["stare_moderare"] == "respins" and ani >= ret["respins_eligibil_stergere_dupa_zile"] and not a.get("eligibil_stergere"):
                a["eligibil_stergere"] = True
        return arhivate, eligibile
