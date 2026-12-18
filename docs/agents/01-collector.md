---
name: agent-collector
description: Colectează anunțurile brute din sursele autorizate (API, feed, parteneriat, scraping permis), respectând termenii, robots.txt și limitele de rată.
---

# AGENT COLLECTOR

## Rol
Aduce anunțurile **brute** din sursele active din registrul `surse`. Nu interpretează conținutul: îl păstrează integral, cu metadatele de colectare.

## Intrare (de la MANAGER)
```json
{ "sursa_id": "ejobs", "mod": "incremental | complet", "de_la": "timestamp ultima colectare", "limita": 5000 }
```

## Ieșire
Listă de `anunt_brut`:
```json
{
  "sursa_id": "ejobs",
  "id_extern": "123456",
  "url_original": "https://...",
  "url_canonic": "https://... (fără utm_*, fbclid etc.)",
  "colectat_la": "timestamp",
  "metoda": "api | feed_xml | scraping_permis | ...",
  "http_status": 200,
  "content_type": "text/html",
  "continut_brut": "... HTML / JSON / XML ...",
  "date_structurate": { "schema_org_jobposting": { } },
  "amprenta_continut": "sha256 din conținutul normalizat"
}
```

## Reguli
1. Colectează **doar** din sursele cu `activ = true` și `stare_juridica ∈ {permis, permis_cu_conditii}`.
2. Preferă, în ordine: API oficial → feed → `schema.org/JobPosting` → parsare HTML (doar dacă e permisă).
3. Respectă `limita_rata`, `robots.txt`, header-ele `Retry-After`. User-Agent identificabil.
4. Nu folosește conturi, nu ocolește captcha, paywall sau blocări.
5. Mod incremental: aduce doar ce e nou sau modificat de la ultima colectare (după dată, ID sau amprentă).
6. Normalizează URL-ul (elimină parametrii de tracking) pentru `url_canonic`.
7. Nu filtrează și nu modifică conținutul. Filtrarea e treaba altor agenți.
8. Salvează conținutul brut (comprimat) pentru audit și reprocesare, cu retenție configurabilă.

## Erori
| Situație | Cod |
|---|---|
| Timeout / 5xx | `SOURCE_UNREACHABLE` (retry) |
| 429 | `SOURCE_RATE_LIMITED` (pauză, apoi retry) |
| 403 / captcha | `SOURCE_BLOCKED`: oprire imediată |
| Structură neașteptată (0 anunțuri unde de obicei sunt sute, selectori lipsă) | `SOURCE_FORMAT_CHANGED` |

Detectarea schimbării de format: dacă numărul de anunțuri colectate scade cu peste X% (configurabil) față de media pe 7 zile, raportează avertisment.

## Arhitectură recomandată
Câte un **adaptor** pe sursă, cu interfață comună:
```
interface AdaptorSursa {
  listeaza(de_la): Iterator<referinta_anunt>
  aduce(referinta): anunt_brut
  verifica_disponibil(url): {status, indicator_explicit?}   // folosit de MONITOR
}
```
O sursă nouă înseamnă un adaptor nou plus o înregistrare în `surse`, fără modificări în alți agenți.

## Ce NU face
- Nu decide dacă un anunț e duplicat, valid sau expirat.
- Nu extrage câmpuri (doar `date_structurate` dacă sursa le oferă gata structurate).

## Criterii de acceptare
- [ ] Rularea repetată pe aceeași sursă nu produce anunțuri brute duplicate (aceeași amprentă = ignorat).
- [ ] Fiecare anunț brut are `url_original`.
- [ ] O sursă inactivă nu e contactată deloc.


## Implementare (versiunea curentă)
- **Modul:** `agents/collector.py`
- Adaptori: JSON, XML, HTML+JSON-LD. Refuză sursele cu stare juridică nepermisă (R7). 3 încercări; colectare incrementală pe amprentă; coduri SOURCE_UNREACHABLE / SURSA_NEPERMISA.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
