"""Teste de integrare ale pipeline-ului. Rulează: python3 -m unittest discover -s tests -v   (din rădăcina proiectului)
ATENȚIE: refac baza generată (data/, site/data, admin/data.js) din sursele simulate."""
import json, os, unittest
from agents import run
from agents.common import ROOT, anunt_id
from agents.manager import Manager
from agents.database import Baza
from agents import salary, duplicates, common


def titlu_id(baza, titlu):
    return [a for a in baza.anunturi.values() if a["titlu"] == titlu]


class Pipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        run.reset()
        cls.m = Manager()
        cls.rap = [cls.m.ruleaza(z) for z in (1, 2, 3, 4)]
        cls.baza = Baza()
        with open(os.path.join(ROOT, "site", "data", "joburi.json"), encoding="utf-8") as f:
            cls.publice = json.load(f)["joburi"]

    @classmethod
    def tearDownClass(cls):
        run.main(["--reset", "--toate"])   # lasă baza și site/data în starea curată a demonstrației (fără decizii de test)

    def cu_id(self, sursa, ext):
        return self.baza.anunturi[anunt_id(sursa, ext)]

    def test_numai_verificate_publicate_cu_sursa(self):
        for j in self.publice:
            self.assertTrue(j["verificat"])
            self.assertTrue(j["url_original"].startswith("https://"))
        publice_ids = {j["id"] for j in self.publice}
        for a in self.baza.anunturi.values():
            if a["stare_verificare"] in ("respins", "suspect"):
                self.assertNotIn(a["id"], publice_ids, a["titlu"])

    def test_frauda_respinsa_si_suspecte_neafisate(self):
        self.assertEqual(self.cu_id("ex_angajator_a", "a9")["stare_verificare"], "respins")
        for ext in ("a10", "a11", "a14"):
            self.assertEqual(self.cu_id("ex_angajator_a", ext)["stare_verificare"], "suspect", ext)

    def test_sursa_neverificata_refuzata_r7(self):
        self.assertFalse([a for a in self.baza.anunturi.values() if a["sursa_id"] == "ex_neverificat_d"])
        self.assertEqual(self.rap[0]["surse"]["ex_neverificat_d"]["stare"], "refuzata_r7")

    def test_duplicate_cross_sursa_dar_nu_alt_oras(self):
        a1, b1 = self.cu_id("ex_angajator_a", "a1"), self.cu_id("ex_agentie_b", "b1")
        self.assertEqual(a1["grup_duplicate_id"], b1["grup_duplicate_id"])
        self.assertNotEqual(a1["este_principal_in_grup"], b1["este_principal_in_grup"])
        a2 = self.cu_id("ex_angajator_a", "a2")  # b4: același angajator/titlu, alt oraș
        b4 = self.cu_id("ex_agentie_b", "b4")
        self.assertFalse(b4.get("grup_duplicate_id") and b4["grup_duplicate_id"] == a2.get("grup_duplicate_id"))
        # o singură afișare pe grup
        grupuri = {}
        for j in self.baza.anunturi.values():
            if j.get("grup_duplicate_id") and j["este_principal_in_grup"]:
                grupuri[j["grup_duplicate_id"]] = grupuri.get(j["grup_duplicate_id"], 0) + 1
        self.assertTrue(all(n == 1 for n in grupuri.values()))

    def test_ciclu_viata_r9(self):
        a3 = self.cu_id("ex_angajator_a", "a3")          # absent zilele 2-4: 404
        self.assertEqual(a3["stare_ciclu"], "expirat")
        self.assertEqual(self.cu_id("ex_angajator_a", "a6")["stare_ciclu"], "expirat")   # indicator explicit
        b5 = self.cu_id("ex_agentie_b", "b5")            # 503 zilele 2-3, revine ziua 4
        self.assertEqual(b5["stare_ciclu"], "activ")
        stari = [h["valoare_noua"] for h in self.baza.istoric if h["anunt_id"] == b5["id"] and h["camp"] == "stare_ciclu"]
        self.assertIn("posibil_indisponibil", stari)
        self.assertEqual(stari[-1], "activ")

    def test_sursa_cazuta_nu_schimba_nimic(self):
        c = [a for a in self.baza.anunturi.values() if a["sursa_id"] == "ex_cariere_c"]
        for a in c:
            h = [x for x in self.baza.istoric if x["anunt_id"] == a["id"] and x["camp"] == "stare_ciclu" and x["timestamp"].startswith("2026-12-20")]
            self.assertFalse(h, f"{a['titlu']} și-a schimbat starea în ziua în care sursa era căzută")
        self.assertEqual(self.rap[2]["status"], "PARȚIAL")

    def test_expirat_la_sosire_nepublicat(self):
        c4 = self.cu_id("ex_cariere_c", "c4")
        self.assertNotIn(c4["id"], {j["id"] for j in self.publice})

    def test_modificare_salariu_in_istoric(self):
        a1 = self.cu_id("ex_angajator_a", "a1")
        self.assertEqual(a1["salariu_min_sursa"], 9000)
        campuri = [h for h in self.baza.istoric if h["anunt_id"] == a1["id"] and h["camp"] == "salariu_min_sursa"]
        self.assertTrue(campuri and campuri[-1]["valoare_veche"] == 8000)

    def test_idempotenta(self):
        inainte = json.dumps(self.baza.anunturi, sort_keys=True)
        n = len(self.baza.istoric)
        r = Manager().ruleaza(4, forteaza=True)   # aceeași zi, rulată a doua oară
        dupa = Baza()
        self.assertEqual(r["rezultate"]["noi"], 0)
        self.assertEqual(len(dupa.anunturi), len(self.baza.anunturi))
        self.assertEqual(len(dupa.istoric), n)
        self.assertEqual(json.dumps(dupa.anunturi, sort_keys=True), inainte)

    def test_zz_decizie_admin_aprobare_publica_cu_istoric(self):
        a14 = self.cu_id("ex_angajator_a", "a11")      # suspect (salariu nerealist)
        cale = os.path.join(ROOT, "data", "decizii_admin.json")
        json.dump({"decizii": [{"id": a14["id"], "actiune": "aprobat", "motiv": "verificat telefonic (test)", "data": "2026-12-21"}]}, open(cale, "w"))
        try:
            Manager().ruleaza(4, forteaza=True)
            self.assertIn(a14["id"], {j["id"] for j in json.load(open(os.path.join(ROOT, "site", "data", "joburi.json"), encoding="utf-8"))["joburi"]})
            self.assertTrue([h for h in Baza().istoric if h["anunt_id"] == a14["id"] and h["agent"] == "ADMIN"])
        finally:
            os.remove(cale)

    def test_brut_net_nu_se_confunda(self):
        for j in self.publice:
            s = j["salariu"]
            if s and not s["negociabil"] and s["tip"] == "brut":
                self.assertTrue(j["salariu_net"]["estimat"], j["titlu"])   # net apare doar ca estimare marcată
            if s and s["tip"] in ("net", "brut") and j["salariu_net"] and j["salariu_net"]["estimat"]:
                self.assertTrue(j["salariu_net"]["estimare"]["ipoteze"])

    def test_nimic_sters_fizic(self):
        # fiecare anunț expirat/respins rămâne în bază
        self.assertTrue(any(a["stare_ciclu"] == "expirat" for a in self.baza.anunturi.values()))
        self.assertGreaterEqual(len(self.baza.anunturi), 24)

    def test_fara_date_personale_in_publicare(self):
        txt = open(os.path.join(ROOT, "site", "data", "joburi.json"), encoding="utf-8").read()
        for interzis in ("@", "+40", "contact_"):
            self.assertNotIn(interzis, txt)


if __name__ == "__main__":
    unittest.main()
