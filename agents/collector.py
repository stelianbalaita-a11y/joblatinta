"""AGENT COLLECTOR: aduce anunțurile brute din sursele autorizate.

Reguli aplicate (docs/shared/REGULI-OBLIGATORII.md, R7): colectează DOAR din surse active cu stare_juridica permisă.
În demonstrație, sursele sunt fișiere locale (sources/<sursa>/ziuaN/); logica de adaptor e aceeași ca pentru o sursă reală:
`listeaza()` aduce anunțurile, `verifica()` răspunde la întrebarea „mai există anunțul?” (folosită de MONITOR).
"""
import json, os, re
import xml.etree.ElementTree as ET
from .common import (SOURCES_DIR, EroareAgent, raspuns, sha, url_canonic, curata_html, cu_retry)

STARI_PERMISE = {"permis", "permis_cu_conditii"}


class Adaptor:
    """Interfață comună. Fiecare sursă nouă înseamnă un adaptor nou plus o înregistrare în config/surse.json."""
    def __init__(self, sursa, ziua):
        self.sursa, self.ziua = sursa, ziua
        self.dir = os.path.join(SOURCES_DIR, sursa["id"], f"ziua{ziua}")

    def stare_sursa(self):
        st = self._status()
        return st.get("sursa", 200)

    def _status(self):
        p = os.path.join(self.dir, "_status.json")
        return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}

    def listeaza(self):
        raise NotImplementedError

    def verifica(self, url):
        """Returnează {"http": cod, "indicator": None|"expirat"|"ocupat"|"retras", "sursa_functionala": bool}."""
        st = self._status()
        functionala = st.get("sursa", 200) == 200
        if not functionala:
            return {"http": st["sursa"], "indicator": None, "sursa_functionala": False}
        if url in st.get("indicatori", {}):
            return {"http": 200, "indicator": st["indicatori"][url], "sursa_functionala": True}
        if url in st.get("urls", {}):
            return {"http": st["urls"][url], "indicator": None, "sursa_functionala": True}
        return {"http": 404, "indicator": None, "sursa_functionala": True}


class AdaptorJson(Adaptor):
    def listeaza(self):
        p = os.path.join(self.dir, "joburi.json")
        if not os.path.exists(p):
            raise EroareAgent("SOURCE_UNREACHABLE", f"{self.sursa['id']}: nu există date pentru ziua {self.ziua}", recuperabil=True)
        brut = open(p, encoding="utf-8").read()
        for x in json.loads(brut)["joburi"]:
            yield {"id_extern": str(x["id"]), "url_original": x["url"], "format": "json", "date": x}


class AdaptorXml(Adaptor):
    def listeaza(self):
        p = os.path.join(self.dir, "feed.xml")
        if not os.path.exists(p):
            raise EroareAgent("SOURCE_UNREACHABLE", f"{self.sursa['id']}: feed lipsă", recuperabil=True)
        try:
            radacina = ET.parse(p).getroot()
        except ET.ParseError as e:
            raise EroareAgent("SOURCE_FORMAT_CHANGED", f"XML invalid: {e}")
        for j in radacina.findall("job"):
            d = {c.tag: (c.text or "") for c in j}
            yield {"id_extern": d["id"], "url_original": d["url"], "format": "xml", "date": d}


class AdaptorJsonLd(Adaptor):
    def listeaza(self):
        if self.stare_sursa() != 200:
            raise EroareAgent("SOURCE_UNREACHABLE", f"{self.sursa['id']}: sursa răspunde {self.stare_sursa()}", recuperabil=True)
        idx = os.path.join(self.dir, "index.html")
        if not os.path.exists(idx):
            raise EroareAgent("SOURCE_UNREACHABLE", f"{self.sursa['id']}: index lipsă", recuperabil=True)
        for ref in re.findall(r'href="(job-[^"]+\.html)"', open(idx, encoding="utf-8").read()):
            pagina = open(os.path.join(self.dir, ref), encoding="utf-8").read()
            m = re.search(r'<script type="application/ld\+json">(.*?)</script>', pagina, re.S)
            if not m:
                continue  # fără marcaj JobPosting, anunțul nu se extrage (nu se ghicește din HTML)
            ld = json.loads(m.group(1))
            if ld.get("@type") != "JobPosting":
                continue
            yield {"id_extern": ref[4:-5], "url_original": ld["url"], "format": "jsonld", "date": ld}


ADAPTOARE = {"json": AdaptorJson, "xml": AdaptorXml, "html_jsonld": AdaptorJsonLd}


def adaptor_pentru(sursa, ziua):
    return ADAPTOARE[sursa["formatul"]](sursa, ziua)


def colecteaza(surse, ziua, config, jurnal, db_amprente):
    """Returnează (brute, vazute, status_surse).

    brute: anunțuri noi sau modificate. vazute: {sursa_id: set(id_extern)} pentru ce apare în feed (folosit de MONITOR).
    db_amprente: {(sursa_id, id_extern): amprenta} din baza existentă, pentru colectare incrementală.
    """
    brute, vazute, status = [], {}, {}
    for s in surse:
        sid = s["id"]
        if not s.get("activ"):
            status[sid] = {"stare": "dezactivata", "mesaj": "sursă inactivă"}
            continue
        if s.get("stare_juridica") not in STARI_PERMISE:
            # R7: fără permisiune documentată, sursa nu e contactată deloc
            jurnal.scrie("COLLECTOR", "avertisment", "SURSA_NEPERMISA", f"{sid} refuzată: stare_juridica={s.get('stare_juridica')}")
            status[sid] = {"stare": "refuzata_r7", "mesaj": f"stare_juridica={s.get('stare_juridica')}"}
            continue
        adaptor = adaptor_pentru(s, ziua)
        try:
            lista = cu_retry(lambda: list(adaptor.listeaza()), config, jurnal, "COLLECTOR")
        except EroareAgent as e:
            status[sid] = {"stare": "eroare", "cod": e.cod, "mesaj": e.mesaj}
            continue
        vazute[sid] = {x["id_extern"] for x in lista}
        noi = 0
        for x in lista:
            continut = json.dumps(x["date"], ensure_ascii=False, sort_keys=True)
            amprenta = sha(continut)
            x.update({"sursa_id": sid, "url_canonic": url_canonic(x["url_original"]), "amprenta": amprenta})
            if db_amprente.get((sid, x["id_extern"])) == amprenta:
                continue  # neschimbat: doar se reconfirmă prezența (în MANAGER/DATABASE)
            brute.append(x)
            noi += 1
        status[sid] = {"stare": "ok", "in_feed": len(lista), "noi_sau_modificate": noi}
    return brute, vazute, status
