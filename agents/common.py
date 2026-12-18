"""Utilitare comune tuturor agenților: căi, JSON, text, jurnal, răspuns standard, erori, retry."""
import json, os, re, hashlib, unicodedata, html, time, uuid
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CONFIG_DIR = os.path.join(ROOT, "config")
DATA_DIR = os.path.join(ROOT, "data")
DB_DIR = os.path.join(DATA_DIR, "db")
SOURCES_DIR = os.path.join(ROOT, "sources")
NS = uuid.UUID("6f1c2f5e-3d1a-4a77-9b1e-0a5d4e7c9b21")  # spațiu de nume pentru ID-uri deterministe


def load_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1, sort_keys=False)
        f.write("\n")
    os.replace(tmp, path)  # scriere atomică


def cfg(name):
    return load_json(os.path.join(CONFIG_DIR, name + ".json"))


def anunt_id(sursa_id, id_extern):
    """ID stabil: aceeași sursă și același id extern dau mereu același ID (idempotență)."""
    return str(uuid.uuid5(NS, f"{sursa_id}|{id_extern}"))


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def fara_diacritice(t):
    return "".join(c for c in unicodedata.normalize("NFD", t or "") if unicodedata.category(c) != "Mn")


def norm(t):
    """Minuscule, fără diacritice, fără punctuație, spații comprimate. Pentru comparații."""
    t = fara_diacritice(t or "").lower()
    t = re.sub(r"[^a-z0-9+#]+", " ", t)
    return t.strip()


def curata_html(t):
    """Elimină scripturi, stiluri și etichete; păstrează textul. Sanitizare minimă la intrare."""
    t = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", t or "")
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


def url_canonic(url):
    """Elimină parametrii de tracking și ancora."""
    url = (url or "").split("#")[0]
    if "?" in url:
        baza, q = url.split("?", 1)
        keep = [p for p in q.split("&") if not re.match(r"(utm_|fbclid|gclid|ref=)", p)]
        url = baza + ("?" + "&".join(keep) if keep else "")
    return url.rstrip("/")


def url_https_valid(url):
    return bool(re.match(r"^https://[a-z0-9.-]+\.[a-z]{2,}(/[^\s]*)?$", url or "", re.I))


def zi_rulare(config, numar_zi):
    return (date.fromisoformat(config["data_start"]) + timedelta(days=numar_zi - 1)).isoformat()


def acum(data_rulare):
    """Timestamp determinist pentru rularea simulată: data rulării + ora programată."""
    return f"{data_rulare}T03:00:00Z"


# ---------- erori și răspuns standard (docs/shared/PROTOCOL-AGENTI.md) ----------
class EroareAgent(Exception):
    def __init__(self, cod, mesaj, recuperabil=False):
        super().__init__(mesaj)
        self.cod, self.mesaj, self.recuperabil = cod, mesaj, recuperabil


def raspuns(agent, rezultate=None, avertismente=None, erori=None, metrici=None):
    erori = erori or []
    status = "ok" if not erori else ("partial" if rezultate else "eroare")
    return {"agent": agent, "status": status, "rezultate": rezultate or [], "avertismente": avertismente or [],
            "erori": erori, "metrici": metrici or {}}


def cu_retry(functie, config, jurnal=None, agent=""):
    """Reîncearcă doar erorile recuperabile, cu backoff din configurare (în demonstrație, 0 secunde)."""
    pauze = config["erori"]["backoff_secunde"]
    for incercare in range(config["erori"]["retry_maxim"]):
        try:
            return functie()
        except EroareAgent as e:
            if jurnal:
                jurnal.scrie(agent, "avertisment" if e.recuperabil else "eroare", e.cod, f"{e.mesaj} (încercarea {incercare + 1})")
            if not e.recuperabil or incercare == config["erori"]["retry_maxim"] - 1:
                raise
            time.sleep(pauze[min(incercare, len(pauze) - 1)])


class Jurnal:
    """Jurnal de rulare (fără date personale). Se salvează în data/jurnal.jsonl, adăugând la sfârșit."""
    def __init__(self, rulare_id):
        self.rulare_id, self.intrari = rulare_id, []

    def scrie(self, agent, nivel, cod, mesaj, anunt_id_=None):
        self.intrari.append({"rulare_id": self.rulare_id, "agent": agent, "nivel": nivel, "cod": cod, "mesaj": mesaj, "anunt_id": anunt_id_})

    def salveaza(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(os.path.join(DATA_DIR, "jurnal.jsonl"), "a", encoding="utf-8") as f:
            for i in self.intrari:
                f.write(json.dumps(i, ensure_ascii=False) + "\n")
