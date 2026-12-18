"""AGENT MONITOR: reverifică anunțurile existente. Nu declară niciodată expirat un anunț pe baza unei erori temporare (R9).

Returnează DECIZII; AGENTUL DATABASE le aplică (cu istoric).
"""
from datetime import date
from .collector import adaptor_pentru


def monitorizeaza(anunturi, surse, vazute, status_surse, ziua, data_rulare, config):
    m = config["monitor"]
    evenimente = []
    for a in anunturi.values():
        if a["stare_ciclu"] not in ("activ", "posibil_indisponibil"):
            continue
        sid = a["sursa_id"]
        if a.get("ultima_verificare_zi") == data_rulare:
            continue  # idempotent: o singură verificare pe zi
        ev = {"id": a["id"], "sursa_id": sid}
        sursa_ok = status_surse.get(sid, {}).get("stare") == "ok"
        exp = a.get("data_expirarii_sursa")
        if exp and exp < data_rulare:
            ev.update(rezultat="expirat", dovada={"indicator": "data_expirarii_sursa", "valoare": exp})
        elif not sursa_ok:
            ev.update(rezultat="sursa_indisponibila", dovada={"stare_sursa": status_surse.get(sid, {}).get("stare")})
        elif a["id_extern"] in vazute.get(sid, set()):
            ev.update(rezultat="reactivat" if a["stare_ciclu"] == "posibil_indisponibil" else "prezent", dovada={"in_feed": True})
        else:
            r = adaptor_pentru(next(s for s in surse if s["id"] == sid), ziua).verifica(a["url_original"])
            if not r["sursa_functionala"]:
                ev.update(rezultat="sursa_indisponibila", dovada=r)
            elif r["indicator"] in ("expirat", "ocupat", "retras"):
                ev.update(rezultat=r["indicator"], dovada={"indicator_explicit": r["indicator"]})
            elif r["http"] == 410:
                ev.update(rezultat="expirat", dovada={"http": 410})
            elif r["http"] == 200:
                ev.update(rezultat="reactivat" if a["stare_ciclu"] == "posibil_indisponibil" else "prezent", dovada=r)
            else:
                esecuri = a.get("verificari_esuate_consecutive", 0) + 1
                prima = a.get("prima_verificare_esuata") or data_rulare
                ore = (date.fromisoformat(data_rulare) - date.fromisoformat(prima)).days * 24
                dov = {"http": r["http"], "esecuri_consecutive": esecuri, "prima_esec": prima, "ore_de_la_primul_esec": ore}
                if esecuri >= m["esecuri_pentru_expirat"] and ore >= m["ore_minime_pana_la_expirat"]:
                    ev.update(rezultat="expirat", dovada=dov)
                elif esecuri >= m["esecuri_pentru_posibil_indisponibil"]:
                    ev.update(rezultat="posibil_indisponibil", dovada=dov)
                else:
                    ev.update(rezultat="eroare_temporara", dovada=dov)
                ev["esecuri"], ev["prima_esec"] = esecuri, prima
        evenimente.append(ev)
    return evenimente
