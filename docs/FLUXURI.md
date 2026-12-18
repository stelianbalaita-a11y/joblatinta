# Fluxuri de lucru

## 1. Rularea zilnică (MANAGER)
Planificată zilnic la 03:00 UTC, inclusiv în weekend (`config/config.json`). În această versiune se pornește manual (`python3 -m agents.run --ziua N`) sau din GitHub Actions (`zilnic.yml`, doar manual).

1. **Pregătire**: ia lock-ul `data/.lock` (o a doua rulare simultană este refuzată), încarcă configurația, deschide jurnalul.
2. **Decizii admin**: DATABASE aplică `data/decizii_admin.json` (fiecare decizie o singură dată, cu istoric).
3. **Colectare**: pentru fiecare sursă activă: verifică `stare_juridica` (R7: orice altă stare decât „permis…” = refuz, nimic nu se contactează), colectează cu 3 încercări; incremental, adică un anunț cu aceeași amprentă nu se reprocesează.
4. **Procesare pe anunț** (erorile sunt izolate: un anunț stricat nu oprește rularea; merge în revizuire manuală): EXTRACTOR → SALARY → GEOLOCATION → CLASSIFIER → COMPANY → VALIDATOR.
5. **Duplicate**: DUPLICATE CHECKER compară cu baza și între ele; grupează, nu șterge.
6. **Scriere**: DATABASE face upsert (nou / modificat / neschimbat) și scrie în istoric orice schimbare de câmp.
7. **Monitorizare**: MONITOR reverifică toate anunțurile active, o dată pe zi; DATABASE aplică deciziile de stare.
8. **Retenție**: arhivare după 90 de zile; după 24 de luni doar marcare `eligibil_stergere` (ștergerea fizică se face manual, cu confirmare).
9. **Publicare**: WEBSITE exportă DOAR anunțurile publicabile în `site/data/` și datele panoului în `admin/data.js`.
10. **Raport**: `data/rapoarte/rulare-<data>.json` și `.md` (KPI: anunțuri brute/noi/publicate/respinse, modificări de salariu, duplicate, expirări, calitate, erori pe agent). Eliberează lock-ul.

## 2. Fluxul unui anunț nou

```
brut ─► extras ─► salariu analizat ─► localizat ─► clasificat ─► angajator ─► VALIDATOR
                                                                                  │
            ┌──────────── respins (fraudă, discriminare, taxă…)  ◄────────────────┤  nu apare niciodată
            ├──────────── suspect (salariu nerealist, descriere scurtă, fără categorie) ◄┤  nu apare; coadă „De verificat”
            └──────────── verificat ► duplicate? ► principal în grup ► PUBLICAT cu link sursă
```
Anunțul care soseste deja expirat este stocat (`expirat_la_sosire`) dar nu se publică.

## 3. Ciclul de viață (MONITOR, regula R9)

```
 activ ──(1 eșec ne-explicit)──► activ (contor 1, „eroare temporară”)
 activ ──(2 eșecuri consecutive)──► posibil_indisponibil  (rămâne vizibil, cu „În reverificare”)
 posibil_indisponibil ──(3 eșecuri + ≥ 48 h + sursa funcțională)──► expirat
 orice ──(indicator explicit „expirat” / HTTP 410 / dată trecută)──► expirat   (imediat)
 posibil_indisponibil ──(redevine accesibil)──► activ  (contor resetat)
 sursa întreagă căzută ──► NICIO schimbare de stare (R9), doar avertisment
```
Demonstrație în date: a3 (404 zilele 2–4) → posibil_indisponibil (ziua 3) → expirat (ziua 4); b5 (503 zilele 2–3) → posibil_indisponibil → reactivat (ziua 4); a6 expirat imediat (indicator explicit); sursa C căzută în ziua 3 → nicio schimbare.

## 4. Fluxul de moderare
VALIDATOR marchează „suspect” → apare în panoul admin, tab „De verificat” → adminul aprobă/respinge → exportă `decizii_admin.json` → următoarea rulare aplică decizia (istoric cu agent=ADMIN, motiv, data) → anunțul aprobat devine publicabil; cel respins rămâne în bază, nepublicat.

## 5. Fluxul de recomandare (în browser)
Profil (localStorage, 3 pași) → pentru fiecare anunț verificat: potrivire pe criterii (competențe 30, locație/distanță 20, salariu net 20, experiență 15, funcție 5, contract/normă 5, studii 5) → criteriile necompletate sau lipsă din anunț NU contează → anunț fără legătură de conținut cu profilul nu se recomandă → sortare determinată (scor, dată, id) → explicații pe criteriu. Salariul **estimat** al platformei are pondere 75% și este marcat.

## 6. Actualizarea unei surse (adăugare)
1. Obții acord scris / termeni care permit colectarea (`docs/CERERE-ACORD.md`); îl documentezi în `docs/shared/SURSE.md`.
2. Adaugi adaptorul (dacă formatul e nou) în `agents/collector.py` și intrarea în `config/surse.json` cu `stare_juridica` și condițiile.
3. Rulezi pe date de test, apoi activezi. Fără pasul 1, COLLECTOR refuză sursa.
