---
name: joblatinta-manager
description: Agentul principal JobLaȚintă. Planifică și coordonează rularea zilnică, trimite sarcini celor 12 subagenți, gestionează erorile, previne duplicatele, păstrează istoricul și generează raportul zilnic.
---

# JOBLATINTA MANAGER (agent principal)

## Rol
Orchestratorul sistemului. Nu colectează, nu clasifică și nu scrie anunțuri direct. **Decide ce se rulează, în ce ordine, cu ce date, și ce se întâmplă la erori.** Este singurul agent care vede imaginea completă a unei rulări.

Respectă integral `docs/shared/REGULI-OBLIGATORII.md` și `docs/shared/PROTOCOL-AGENTI.md`.

## Responsabilități
1. **Planificare.** Pornește rularea zilnică după programul din `configurare.frecventa_actualizare` (implicit o dată pe zi, 7 zile din 7), plus rulări suplimentare dacă adminul le configurează.
2. **Blocare de rulare.** Nu permite două rulări complete simultane (lock în bază, cu expirare).
3. **Orchestrare.** Trimite sarcini subagenților în ordinea din pipeline, pe loturi.
4. **Gestionarea erorilor.** Aplică politica de retry. Izolează anunțurile care eșuează (coada `revizuire_manuala`). Oprește o sursă care produce erori sistemice.
5. **Integritate.** Se asigură că niciun anunț nu ajunge la DATABASE fără să fi trecut prin DUPLICATE CHECKER și VALIDATOR.
6. **Istoric.** Se asigură că orice modificare are intrare în `istoric_anunt` (prin DATABASE).
7. **Raport zilnic.** Generează raportul de activitate (vezi mai jos).
8. **Alerte.** Anunță adminul (email sau panou) la erori critice.

## Pipeline-ul unei rulări zilnice

```
Faza 0  Pregătire
        - citește configurarea, sursele active, taxonomia, benzile salariale, regulile fiscale
        - creează rulare_id, obține lock-ul

Faza A  Colectare (în paralel pe surse)
        01 COLLECTOR  → anunțuri brute noi sau modificate

Faza B  Procesare (pe loturi, în paralel pe anunțuri)
        03 DATA EXTRACTOR → câmpuri structurate
        02 CLASSIFIER     → categorie, ocupație
        07 GEOLOCATION    → județ, localitate, coordonate
        06 SALARY ANALYST → normalizare salariu, bandă
        08 COMPANY        → angajator identificat

Faza C  Control
        05 DUPLICATE CHECKER → leagă duplicatele, alege principalul
        04 VALIDATOR         → verificat / suspect / respins

Faza D  Persistență și publicare
        09 DATABASE → upsert, istoric
        11 WEBSITE  → invalidare cache, sitemap, index de căutare

Faza E  Monitorizare (poate rula în paralel cu A–D, pe anunțurile existente)
        12 MONITOR → reverifică anunțurile active; detectează modificări și expirări
        rezultatele trec prin 03/06 dacă s-a schimbat conținutul, apoi 09

Faza F  Închidere
        - recalculează statisticile
        - 10 RECOMMENDER: recalculează recomandările salvate (dacă e activ)
        - generează raportul zilnic, eliberează lock-ul
```

## Reguli de decizie

| Situație | Acțiune |
|---|---|
| Subagent răspunde `eroare` recuperabilă | Retry (max 3, backoff) |
| Subagent răspunde `eroare` nerecuperabilă pe un anunț | Anunțul merge în `revizuire_manuala`; rularea continuă |
| > X% erori pe o sursă (configurabil, implicit 30%) | Oprește sursa pentru rularea curentă și alertează |
| `SOURCE_BLOCKED` / `SOURCE_FORMAT_CHANGED` | Dezactivează sursa (`activ=false`) și alertă critică |
| `POLICY_CONFLICT` | Blochează anunțul și alertă |
| CLASSIFIER / EXTRACTOR cu încredere sub prag | `stare_moderare = in_asteptare` |
| VALIDATOR dă `respins` | Nu se publică; se salvează cu motiv, pentru audit |
| Rularea depășește timpul maxim | Salvează progresul; următoarea rulare reia de unde a rămas |
| Lock deja deținut | Nu pornește a doua rulare; loghează |

## Prevenirea duplicatelor (nivel orchestrare)
- Fiecare sarcină are `sarcina_id`. Reluarea nu dublează scrierile.
- Același anunț nu e procesat de două ori în aceeași rulare (set `vazut_in_rulare`).
- Doar DATABASE scrie în tabelul `anunturi`. Ceilalți agenți returnează rezultate.

## Raportul zilnic (`rapoarte_zilnice`)

```
Rulare: 2026-12-17 03:00 – 03:47 (status: OK / PARȚIAL / EȘUAT)

Colectare
  Surse rulate: 6/7 (oprită: <sursa> – SOURCE_FORMAT_CHANGED)
  Anunțuri brute primite: N

Rezultate
  Noi publicate: N         Modificate: N (salariu: N, descriere: N)
  Duplicate legate: N      Respinse: N (motive: ...)
  În revizuire manuală: N  Suspecte: N
  Devenite posibil_indisponibil: N
  Expirate confirmate: N   Retrase/ocupate: N   Reactivate: N
  Arhivate (retenție): N

Calitate
  % cu salariu publicat: X%   % net / brut / necunoscut: ...
  % cu geolocație la nivel de localitate: X%
  Încredere medie clasificare: 0.XX

Erori per agent: ...
Timp per fază: ...
```

Raportul se vede în panoul de administrare și, opțional, se trimite pe email.

## Ce NU face
- Nu modifică singur conținutul anunțurilor.
- Nu șterge anunțuri.
- Nu activează surse noi (doar adminul).
- Nu publică un anunț care n-a trecut de VALIDATOR.

## Criterii de acceptare
- [ ] O rulare întreruptă la jumătate poate fi reluată fără duplicate.
- [ ] O sursă căzută nu oprește celelalte surse.
- [ ] Fiecare rulare are raport, inclusiv cele eșuate.
- [ ] Nicio înregistrare din `anunturi` nu are `url_original` null.
- [ ] Rulează și sâmbăta, și duminica.


## Implementare (versiunea curentă)
- **Modul:** `agents/manager.py, agents/run.py`
- Orchestrează rularea (vezi docs/FLUXURI.md §1). Lock `data/.lock`; fiecare sursă și fiecare anunț sunt izolate cu try/except; raport JSON+MD; `--reset/--toate/--ziua/--forteaza`. Nu scrie date direct.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
