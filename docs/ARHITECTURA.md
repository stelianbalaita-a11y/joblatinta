# Arhitectura JobLaȚintă

> Stare: **funcțional în simulare** (surse fictive, `.invalid`). Totul rulează local, fără servicii plătite. Ce este simulat este marcat explicit în `docs/OPERARE.md#ce-este-simulat`.

## 1. Vedere de ansamblu

```
 config/*.json ─────────────┐
                            ▼
 surse AUTORIZATE ──► COLLECTOR ─► EXTRACTOR ─► SALARY ─► GEOLOCATION ─► CLASSIFIER ─► COMPANY ─► VALIDATOR
 (feed JSON/XML/HTML+JSON-LD)                                                                          │
        ▲                                                                                              ▼
        │                         MANAGER (agentul principal) ◄──────────── DUPLICATES ◄───────────────┘
        │                          │  planifică, ordonează, izolează erorile, ține lock, raportează
        │                          ▼
        │                      DATABASE  (singurul scriitor: upsert, stări, istoric append-only, retenție)
        │                          │
   MONITOR (reverifică ◄───────────┤
   anunțurile existente)           ▼
                              WEBSITE ─► site/data/joburi.{json,js}  (DOAR anunțuri verificate, cu sursa originală)
                                     └─► admin/data.js               (local, nepublic)
                                              │
                         site (static) ◄──────┘        RECOMANDER: scorul de potrivire rulează în browser (site/js/comun.js)
                         admin (local) ──► decizii_admin.json ──► MANAGER la rularea următoare
```

Cod: pachetul `agents/` (Python 3, doar biblioteca standard). Punct de intrare: `python3 -m agents.run`.

## 2. Principii

| Principiu | Cum este realizat |
|---|---|
| **Acuratețe** | Fiecare câmp are provenință (`meta_campuri`: `declarat` / `extras` / `inferat` / `estimat` / `absent`). Nu se inventează valori. Salariul net/brut nu se convertește decât ca estimare marcată. Ambiguitățile (ex. localitate omonimă) se păstrează ca ambiguitate. |
| **Doar verificat** | `website._publicabil()` cere: ciclu activ, moderare aprobată, `verificat`, principal în grupul de duplicate, `url_original` https. Site-ul are încă o barieră în browser. |
| **Securitate** | vezi `docs/SECURITATE.md` |
| **Scalabilitate** | adaptor pe sursă (sursă nouă = un adaptor + o înregistrare), colectare incrementală pe amprentă, agenți fără stare, un singur scriitor în date, ID-uri deterministe. Calea de creștere: JSON → PostgreSQL și rulare pe coadă; vezi §6. |
| **Experiență utilizator** | profil în 3 pași, filtre, scor cu explicații, distanță, pagini de recomandări, linkul sursei și data ultimei verificări pe fiecare anunț. |
| **Idempotență** | ID = uuid5(sursă, id_extern); amprentă de conținut; o verificare/zi; a doua rulare în aceeași zi nu schimbă nimic (test: `test_idempotenta`). |

## 2b. Reguli privind candidatul (R11–R16)
Impuse de proprietarul proiectului, în `docs/shared/REGULI-OBLIGATORII.md`: AI analizează profilul doar pentru recomandări; scorurile sunt vizibile numai candidatului; fără clasamente sau transmiteri către angajatori; candidatul decide unde și când aplică; AI nu respinge persoane. Arhitectural: nu există parte de angajator, profilul nu părăsește browserul, agenții de pe server lucrează doar cu anunțuri. Verificat de `tests/test_reguli_candidat.py`.

## 3. Agenții (rol, modul, fișier de specificație)

| # | Agent | Modul | Specificație |
|---|---|---|---|
| 0 | MANAGER | `agents/manager.py`, `agents/run.py` | `docs/agents/00-joblatinta-manager.md` |
| 1 | COLLECTOR | `agents/collector.py` | `01-collector.md` |
| 2 | CLASSIFIER | `agents/classifier.py` | `02-classifier.md` |
| 3 | DATA EXTRACTOR | `agents/extractor.py` | `03-data-extractor.md` |
| 4 | VALIDATOR | `agents/validator.py` | `04-validator.md` |
| 5 | DUPLICATE CHECKER | `agents/duplicates.py` | `05-duplicate-checker.md` |
| 6 | SALARY ANALYST | `agents/salary.py` | `06-salary-analyst.md` |
| 7 | GEOLOCATION | `agents/geolocation.py` | `07-geolocation.md` |
| 8 | COMPANY | `agents/company.py` | `08-company.md` |
| 9 | DATABASE | `agents/database.py` | `09-database.md` |
| 10 | RECOMMENDER | `site/js/comun.js` (`potrivire`), `site/js/recomandari.js` | `10-recommender.md` |
| 11 | WEBSITE | `agents/website.py`, `site/`, `admin/` | `11-website.md` |
| 12 | MONITOR | `agents/monitor.py` | `12-monitor.md` |

Comunicarea dintre agenți respectă `docs/shared/PROTOCOL-AGENTI.md`: funcții pure care primesc/returnează structuri, fără acces la fișiere (excepție: COLLECTOR citește sursa, DATABASE scrie datele). Fiecare eroare capătă un cod și intră în `data/jurnal.jsonl`.

## 4. Modelul de date

Schema completă: `docs/shared/SCHEMA-ANUNT.md`. În implementare, bazul este `data/db/` (JSON: `anunturi.json`, `angajatori.json`, `istoric.jsonl`, `stare.json`). Câmpuri-cheie ale unui anunț:

- identitate: `id`, `sursa_id`, `id_extern`, `url_original`, `url_canonic`, `amprenta_continut`
- conținut: titlu, angajator, locație (+ lat/lng și `precizie_geo`), categorie (+ `scor_incredere_clasificare`, `motiv_clasificare`), experiență, studii, competențe, descriere
- salariu: valorile **din sursă** (`salariu_min_sursa`, `tip_salariu`, …) separat de cele **normalizate** (`salariu_net_lunar_*_ron`) și `salariu_estimare` (metodă, ipoteze, versiunea regulilor)
- ciclu de viață: `stare_ciclu` (activ → posibil_indisponibil → expirat/ocupat/retras), `stare_verificare` (verificat / suspect / respins), `stare_moderare`, contoare de verificări eșuate
- duplicate: `grup_duplicate_id`, `este_principal_in_grup`, `duplicat_tip`, `duplicat_scor`

## 5. Stări și tranziții

Detaliat în `docs/FLUXURI.md`. Regula centrală (R9): **un anunț inaccesibil temporar nu este expirat.** Expirarea cere dovadă explicită (indicator „expirat”, 410, dată trecută) sau 3 eșecuri consecutive + cel puțin 48 de ore + sursa funcțională în rest. Dacă toată sursa e căzută, nimic nu își schimbă starea.

## 6. Scalare (de la proiect de test la producție)

| Acum (test, buget 0) | La creștere |
|---|---|
| JSON pe disc, scriere atomică, lock-fișier | PostgreSQL (+ PostGIS pentru distanțe), tranzacții |
| Rulare secvențială din linia de comandă / manual în GitHub Actions | planificator (cron) + coadă pe sursă, agenți în paralel; DATABASE rămâne singurul scriitor |
| Distanța din coordonate aproximative din gazetteer | geocodare cu sursă oficială și licență clară |
| Scorul de potrivire în browser | același algoritm în API, cu profil stocat doar cu consimțământ |
| Panou local de administrare | aplicație cu autentificare (SSO/MFA), roluri și jurnal de audit |

Limite cunoscute: reguli fiscale ilustrative și neconfirmate de un contabil; coordonatele din gazetteer sunt aproximative; nu există încă integrare cu surse reale (necesită acorduri, vezi `docs/CERERE-ACORD.md`).
