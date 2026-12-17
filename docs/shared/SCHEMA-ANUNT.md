---
name: schema-anunt
description: Structura canonică a unui anunț de angajare în JobLaȚintă, enumerările permise și ciclul de viață al stărilor.
---

# Schema canonică a unui anunț

Toți agenții citesc și scriu anunțuri în acest format. Un câmp necunoscut este `null`, niciodată un șir gol sau o valoare inventată.

Fiecare câmp de conținut are asociată, în `meta_campuri`, **proveniența**:
`extras` (citit direct din sursă) · `dedus` (dedus logic, cu justificare) · `estimat` (calculat cu ipoteze) · `corectat_admin` (corectat manual) · `absent`.

## 1. Identificare

| Câmp | Tip | Obligatoriu | Descriere |
|---|---|---|---|
| `id` | UUID | da | ID intern JobLaȚintă, stabil pe toată durata de viață |
| `sursa_id` | string | da | Cheia sursei din registrul de surse (ex. `ejobs`) |
| `id_extern` | string | nu | ID-ul anunțului la sursă, dacă există |
| `url_original` | URL | da | Linkul către anunțul original |
| `url_canonic` | URL | nu | URL normalizat (fără parametri de tracking) |
| `grup_duplicate_id` | UUID | nu | Grupul de anunțuri identice din surse diferite |
| `este_principal_in_grup` | bool | da | Anunțul afișat pentru grup |
| `amprenta_continut` | string | da | Hash al conținutului normalizat, pentru detectarea modificărilor |

## 2. Conținut

| Câmp | Tip | Descriere |
|---|---|---|
| `titlu` | string | Denumirea postului, așa cum apare |
| `titlu_normalizat` | string | Denumire curățată (fără „URGENT!!!”, majuscule excesive etc.) |
| `cod_cor` | string \| null | Codul ocupației COR, dacă poate fi stabilit (vezi `TAXONOMIE.md`) |
| `angajator_id` | UUID \| null | Legătura cu entitatea Angajator |
| `angajator_nume_afisat` | string \| null | Numele exact din anunț |
| `angajator_confidential` | bool | `true` dacă anunțul spune explicit „angajator confidențial” |
| `prin_agentie` | bool \| null | Anunț publicat de o agenție de recrutare |
| `agentie_id` | UUID \| null | Agenția, dacă e cazul |
| `descriere_responsabilitati` | text \| null | |
| `cerinte` | text \| null | |
| `beneficii` | text \| null | |
| `descriere_completa` | text | Textul integral, păstrat pentru audit (afișarea poate fi limitată, vezi `SURSE.md`) |
| `limba_anunt` | ISO 639-1 | `ro`, `en`, `hu` … |

## 3. Clasificare

| Câmp | Tip | Valori |
|---|---|---|
| `categorie_id` | string | Din `TAXONOMIE.md` |
| `subcategorie_id` | string \| null | Din `TAXONOMIE.md` |
| `categorii_secundare` | string[] | Max. 2 |
| `scor_incredere_clasificare` | 0–1 | |
| `nivel_experienta` | enum \| null | `fara_experienta`, `junior`, `mid`, `senior`, `lead`, `management` |
| `experienta_ani_min` | int \| null | Doar dacă apare explicit |
| `studii` | enum \| null | `fara_studii`, `gimnaziu`, `profesionala`, `liceu`, `postliceala`, `superioare`, `master`, `doctorat` |
| `tip_contract` | enum \| null | `cim_nedeterminat`, `cim_determinat`, `pfa_colaborare`, `internship`, `sezonier`, `zilier`, `altul` |
| `norma` | enum \| null | `full_time`, `part_time`, `colaborare` |
| `program_lucru` | string \| null | Text liber extras (ex. „L–V 8–16”, „ture 12/24”) |
| `ture` | bool \| null | |
| `mod_lucru` | enum \| null | `remote`, `hibrid`, `sediu` |
| `remote_restrictie_tara` | string \| null | ex. „doar România” |

## 4. Localizare

| Câmp | Tip | Descriere |
|---|---|---|
| `tara` | ISO 3166-1 | `RO` implicit |
| `judet_cod` | string \| null | Cod auto (`B`, `IF`, `CJ` …) |
| `localitate_siruta` | int \| null | Cod SIRUTA |
| `localitate_nume` | string \| null | |
| `adresa_lucru` | string \| null | Doar adresa sediului sau a punctului de lucru, niciodată adrese personale |
| `lat`, `lng` | float \| null | |
| `precizie_geo` | enum | `adresa`, `localitate`, `judet`, `tara`, `necunoscuta` |
| `locatii_multiple` | object[] | Pentru anunțuri cu mai multe orașe |

## 5. Salariu (vezi `SALARII.md`)

| Câmp | Tip | Descriere |
|---|---|---|
| `salariu_min_sursa`, `salariu_max_sursa` | decimal \| null | Exact ca în sursă |
| `moneda` | ISO 4217 \| null | `RON`, `EUR` … |
| `perioada_salariu` | enum \| null | `ora`, `zi`, `luna`, `an` |
| `tip_salariu` | enum | `net`, `brut`, `necunoscut` |
| `salariu_negociabil` | bool | Doar dacă sursa spune explicit |
| `salariu_publicat` | bool | |
| `salariu_net_lunar_min_ron`, `..._max_ron` | decimal \| null | Normalizat pentru filtre; poate fi `estimat` |
| `salariu_estimare` | object \| null | `{metoda, ipoteze[], versiune_reguli_fiscale, data_curs_valutar}` |
| `banda_salariala_id` | string | Din `SALARII.md` |

## 6. Aplicare și contact

| Câmp | Tip | Descriere |
|---|---|---|
| `modalitate_aplicare` | enum \| null | `pe_sursa`, `email`, `telefon`, `formular_angajator`, `in_persoana` |
| `url_aplicare` | URL \| null | |
| `contact_public` | object \| null | `{email, telefon, persoana}`; doar datele publicate pentru aplicare (R4) |

## 7. Date și stări

| Câmp | Tip | Descriere |
|---|---|---|
| `data_publicarii` | date \| null | Data afișată de sursă; `null` dacă lipsește |
| `data_expirarii_sursa` | date \| null | Dacă sursa o afișează |
| `prima_colectare` | timestamp | |
| `ultima_verificare` | timestamp | Ultima verificare reușită sau încercată |
| `ultima_verificare_reusita` | timestamp | |
| `ultima_modificare` | timestamp | Ultima schimbare de conținut detectată |
| `verificari_esuate_consecutive` | int | |
| `stare_ciclu` | enum | Vezi mai jos |
| `stare_verificare` | enum | `neverificat`, `verificat`, `suspect`, `respins` |
| `stare_moderare` | enum | `auto_aprobat`, `in_asteptare`, `aprobat`, `respins` |
| `motiv_respingere` | string \| null | |

## 8. Ciclul de viață (`stare_ciclu`)

```
  nou ──► activ ──► posibil_indisponibil ──► expirat ──► arhivat ──► (șters fizic, doar după retenție)
            ▲              │
            └──────────────┘ (redevine accesibil)
  activ ──► retras   (sursa indică explicit retragerea)
  activ ──► ocupat   (sursa indică explicit „post ocupat”)
```

- `posibil_indisponibil`: rămâne vizibil, marcat „În reverificare”, sau ascuns, după configurare.
- `expirat` / `retras` / `ocupat`: nu mai apare în căutări. Pagina rămâne accesibilă cu mesaj clar (bun și pentru SEO), cu link spre anunțuri similare.

## 9. Istoric

Tabel separat `istoric_anunt`: `{anunt_id, camp, valoare_veche, valoare_noua, agent, rulare_id, timestamp, motiv}`. Este append-only și nu se modifică niciodată.
