"""Teste de arhitectură pentru R11–R16 (docs/shared/REGULI-OBLIGATORII.md). Verifică codul, nu datele.
Rulează: python3 -m unittest discover -s tests"""
import glob, json, os, re, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fisiere(*modele):
    out = []
    for m in modele:
        out += [f for f in glob.glob(os.path.join(ROOT, m), recursive=True) if os.path.isfile(f)]
    return out


def text(f):
    return open(f, encoding="utf-8").read()


class ReguliCandidat(unittest.TestCase):
    def test_r12_r14_site_si_admin_nu_trimit_nimic_in_retea(self):
        """Niciun cod al site-ului sau al panoului nu poate transmite date (profilul rămâne în browser)."""
        interzis = re.compile(r"\bfetch\s*\(|XMLHttpRequest|sendBeacon|WebSocket|EventSource|<form[^>]*\baction\s*=|\.submit\s*\(|\bmailto:")
        for f in fisiere("site/**/*.js", "site/**/*.html", "admin/*.js", "admin/index.html"):
            if f.endswith(("joburi.js", "data.js")):
                continue
            self.assertIsNone(interzis.search(text(f)), f"{os.path.relpath(f, ROOT)} conține cod de transmitere în rețea")

    def test_r12_profilul_nu_este_in_admin_nici_in_rapoarte(self):
        """Datele de profil nu apar nicăieri în exporturile serverului."""
        campuri = ("salariu_min", "distanta_max", "joburi.profil", "relocare", "mod_lucru_dorit")
        for f in fisiere("agents/*.py"):
            t = text(f)
            self.assertNotIn("joblatinta.profil", t, f)
        for f in fisiere("admin/*.js", "admin/index.html"):
            for c in ("joblatinta.profil", "localStorage", "potrivire("):
                self.assertNotIn(c, text(f), f"{os.path.basename(f)} atinge profilul candidatului ({c})")

    def test_r12_scorul_se_calculeaza_doar_in_browser(self):
        for f in fisiere("agents/*.py"):
            self.assertNotRegex(text(f), r"def\s+potrivire|scor_potrivire|scor_compatibilitate", os.path.basename(f))
        date = text(os.path.join(ROOT, "site/data/joburi.json"))
        self.assertNotRegex(date, r"scor_potrivire|scor_compatibilitate|\"potrivire\"")

    def test_r13_nu_exista_interfata_sau_cod_pentru_angajatori(self):
        for f in fisiere("agents/*.py", "site/*.html", "site/js/*.js", "admin/*"):
            if f.endswith("data.js") or f.endswith("despre.html"):   # despre.html conține declarația „nu facem clasamente”
                continue
            t = text(f).lower()
            for c in ("clasament", "lista_scurta", "lista scurta", "ranking_candidati", "candidati_pentru_angajator"):
                self.assertNotIn(c, t, f"{os.path.basename(f)}: {c}")
        self.assertFalse(fisiere("site/angajator*", "site/employer*", "admin/candidat*"))

    def test_r14_r15_nu_exista_aplicare_automata(self):
        """Singura acțiune de aplicare este un link către sursa originală, deschis de utilizator."""
        for f in fisiere("site/js/*.js", "agents/*.py"):
            t = text(f).lower()
            for c in ("aplica_automat", "auto_apply", "aplica la toate", "trimite_cv", "trimite cv", "programeaza_aplic"):
                self.assertNotIn(c, t, f"{os.path.basename(f)}: {c}")
        for f in fisiere("site/js/explorare.js", "site/js/recomandari.js"):
            self.assertIn('rel="noopener nofollow"', text(f))

    def test_r16_agentii_decid_doar_despre_anunturi(self):
        """Câmpurile de respingere/eliminare există doar pe anunț; niciun agent nu are structură de candidat."""
        for f in fisiere("agents/*.py"):
            t = text(f).lower()
            for c in ("candidat_respins", "elimina_candidat", "respinge_candidat", "filtreaza_candidat", "profil_candidat"):
                self.assertNotIn(c, t, f"{os.path.basename(f)}: {c}")

    def test_r11_profilul_folosit_doar_in_recomandare(self):
        """citesteProfil() se folosește numai în paginile de explorare/recomandare/profil, nu în alte module."""
        folosit = {os.path.basename(f) for f in fisiere("site/js/*.js", "site/*.html") if "citesteProfil(" in text(f)}
        self.assertTrue(folosit <= {"comun.js", "explorare.js", "recomandari.js", "profil.js"}, folosit)


if __name__ == "__main__":
    unittest.main()
