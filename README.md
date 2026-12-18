# JobLaȚintă

Platformă web de recrutare și căutare a locurilor de muncă din România (toate județele, inclusiv București–Ilfov), cu posibilitate de extindere în UE.

Anunțurile sunt colectate automat din surse autorizate, apoi validate, clasificate și deduplicate. Baza de date se actualizează zilnic, inclusiv în weekend. Fiecare anunț publicat păstrează linkul către sursa originală.

> **Stadiu:** platformă funcțională **în simulare**: sistem multi-agent implementat în `agents/` (Python, fără dependențe), site static în `site/`, panou de administrare local în `admin/`, teste în `tests/`. Sursele sunt FICTIVE; sursele reale cer acorduri documentate (R7). Arhitectura: [`docs/ARHITECTURA.md`](docs/ARHITECTURA.md), fluxuri: [`docs/FLUXURI.md`](docs/FLUXURI.md), securitate: [`docs/SECURITATE.md`](docs/SECURITATE.md), operare: [`docs/OPERARE.md`](docs/OPERARE.md). Deciziile luate sunt în [`docs/DECIZII.md`](docs/DECIZII.md), cele deschise în [`INTREBARI.md`](INTREBARI.md).

## Structura documentației

```
docs/
├── agents/                         # câte un fișier .md pentru fiecare agent
│   ├── 00-joblatinta-manager.md    # agentul principal (orchestrator)
│   ├── 01-collector.md
│   ├── 02-classifier.md
│   ├── 03-data-extractor.md
│   ├── 04-validator.md
│   ├── 05-duplicate-checker.md
│   ├── 06-salary-analyst.md
│   ├── 07-geolocation.md
│   ├── 08-company.md
│   ├── 09-database.md
│   ├── 10-recommender.md
│   ├── 11-website.md
│   └── 12-monitor.md
├── shared/                         # reguli și contracte comune tuturor agenților
│   ├── REGULI-OBLIGATORII.md
│   ├── SCHEMA-ANUNT.md
│   ├── PROTOCOL-AGENTI.md
│   ├── TAXONOMIE.md
│   ├── SALARII.md
│   └── SURSE.md
├── ARHITECTURA.md  FLUXURI.md  SECURITATE.md  OPERARE.md  AI-ACT.md
├── ADMIN.md                        # panoul de administrare
└── MVP.md                          # versiunea minimă a site-ului
```

## Pornire rapidă

```bash
python3 -m agents.run --reset --toate                    # rulează 4 zile simulate
python3 -W ignore -m unittest discover -s tests && node tests/test_recomandare.js
```
Apoi deschide `site/index.html` (public) sau `admin/index.html` (local, nepublic).

## Fluxul unei rulări zilnice

```
                    ┌──────────────────────────┐
                    │   JOBLATINTA MANAGER     │  planifică, coordonează, tratează erori,
                    │   (00)                   │  păstrează istoricul, emite raportul zilnic
                    └────────────┬─────────────┘
                                 │
  01 COLLECTOR ──► 03 DATA EXTRACTOR ──► 02 CLASSIFIER ──► 07 GEOLOCATION ──► 06 SALARY ANALYST
                                                                                    │
       ┌────────────────────────────────────────────────────────────────────────────┘
       ▼
  08 COMPANY ──► 05 DUPLICATE CHECKER ──► 04 VALIDATOR ──► 09 DATABASE ──► 11 WEBSITE
                                                              ▲
  12 MONITOR (reverifică anunțurile existente) ───────────────┘
  10 RECOMMENDER (citește din bază, la cererea utilizatorului)
```

Ordinea exactă și paralelizarea se stabilesc în `00-joblatinta-manager.md`.

## Cum se folosesc fișierele

- Fiecare fișier din `docs/agents/` descrie complet un agent: rolul, intrările, ieșirile, regulile, erorile și criteriile de acceptare.
- Toți agenții respectă fișierele din `docs/shared/`. Dacă un fișier de agent și unul comun spun lucruri diferite, are prioritate `REGULI-OBLIGATORII.md`.
- Fișierele au antet YAML (`name`, `description`). Pot fi folosite ca specificație pentru cod, ca prompt de sistem pentru un agent LLM sau copiate în `.claude/agents/` pentru Claude Code.
