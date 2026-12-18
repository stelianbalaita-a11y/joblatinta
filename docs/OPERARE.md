# Operare

## Rulare locală
```bash
python3 scripts/genereaza_date_demo.py      # regenerează sursele simulate (sources/)
python3 -m agents.run --reset --toate       # rulează zilele 1–4 de la zero
python3 -m agents.run --ziua 5              # o zi anume (necesită sources/<sursa>/ziua5)
python3 -W ignore -m unittest discover -s tests   # teste de integrare (refac baza demo)
node tests/test_recomandare.js              # teste pentru scorul de potrivire
```
Rezultate: `data/db/` (baza), `data/rapoarte/` (rapoarte JSON + Markdown), `data/jurnal.jsonl`, `site/data/` (publicat), `admin/data.js` (local).
Panoul de administrare: deschide `admin/index.html` în browser (după o rulare). Deciziile manuale: `data/decizii_admin.json`.

## Ce este simulat
- Toate sursele (`sources/`, domenii `.invalid`) și angajatorii „(exemplu)”; acordurile de colectare sunt **simulate**.
- Baza de date: fișiere JSON în loc de PostgreSQL.
- Regulile fiscale și cursul EUR/RON: ilustrative, neverificate de un contabil.
- Coordonatele localităților: aproximative.
- Planificarea zilnică: neactivată (fără cron); `zilnic.yml` se pornește manual.

## Monitorizare și rapoarte
Raportul fiecărei rulări conține: status (OK/PARȚIAL), starea fiecărei surse, anunțuri noi/publicate/respinse/în așteptare, modificări (inclusiv de salariu), duplicate, rezultatele monitorizării, calitate (salariu publicat, net/brut, precizia localizării, încrederea clasificării) și erorile pe agent. Alertă dacă o sursă depășește `prag_erori_sursa_procent`. Panoul admin afișează aceleași date și istoricul rulărilor.

## Probleme frecvente
| Simptom | Cauză | Soluție |
|---|---|---|
| `RULARE_ACTIVA` | `data/.lock` rămas după o oprire forțată | verifică că nu rulează nimic, apoi `--forteaza` |
| Sursă „refuzată R7” | `stare_juridica` nu e „permis…” | obține acordul; nu modifica starea fără document |
| Anunț „suspect” | validatorul a găsit un indiciu | revizuiește în panoul admin |
| Panoul admin e gol | nu s-a rulat pipeline-ul | `python3 -m agents.run --reset --toate` |

## Publicare site
Workflow-ul `pages.yml` publică doar folderul `site/` (inclusiv `site/data/`). `admin/`, `data/`, `config/` și `sources/` nu se publică.
