---
name: agent-data-extractor
description: Transformă anunțul brut în câmpurile structurate din schema canonică, fără să completeze prin presupuneri ce lipsește.
---

# AGENT DATA EXTRACTOR

## Rol
Citește `anunt_brut` și produce câmpurile din `docs/shared/SCHEMA-ANUNT.md`. **Regula de bază: ce nu e în text rămâne `null`.**

## Intrare
`anunt_brut` de la COLLECTOR (sau de la MONITOR, când conținutul s-a schimbat).

## Ieșire
Anunțul structurat plus `meta_campuri`:
```json
{
  "titlu": "Operator CNC",
  "angajator_nume_afisat": "SC Exemplu SRL",
  "descriere_responsabilitati": "...",
  "cerinte": "...",
  "beneficii": "...",
  "nivel_experienta": "junior",
  "experienta_ani_min": 1,
  "studii": "liceu",
  "tip_contract": null,
  "norma": "full_time",
  "program_lucru": "ture 3x8",
  "mod_lucru": "sediu",
  "locatie_text": "Cluj-Napoca, jud. Cluj",
  "salariu_text": "4.500 - 5.200 lei net",
  "data_publicarii": "2026-12-15",
  "modalitate_aplicare": "pe_sursa",
  "url_aplicare": "https://...",
  "contact_public": { "email": "cariere@exemplu.ro", "telefon": null, "persoana": null },
  "meta_campuri": {
    "tip_contract": { "provenienta": "absent" },
    "nivel_experienta": { "provenienta": "dedus", "nota": "'minim 1 an experiență' → junior" },
    "studii": { "provenienta": "extras", "fragment": "studii medii" }
  },
  "scor_incredere_extragere": 0.87
}
```

## Ordinea surselor de date
1. Date structurate oferite de sursă (API, feed, `schema.org/JobPosting`).
2. Câmpuri HTML clar etichetate.
3. Extragere din text liber (reguli sau LLM).

## Reguli
1. **Fără presupuneri.** Dacă tipul contractului nu e scris, e `null`. Nu se pune „nedeterminat” pentru că „așa e de obicei”.
2. Pentru fiecare valoare extrasă se reține `fragment`, bucata de text din care provine. Se folosește la audit și la verificarea halucinațiilor dacă se folosește LLM.
3. **Verificare anti-halucinație (dacă se folosește LLM):** orice valoare numerică (salariu, ani experiență) trebuie să apară literal în textul sursă. Altfel valoarea e respinsă și câmpul devine `null`.
4. Salariul și locația se extrag ca **text brut** (`salariu_text`, `locatie_text`). Interpretarea lor o fac SALARY ANALYST și GEOLOCATION.
5. **Date personale (R4):** din `contact_public` se elimină ce nu e date de contact pentru aplicare. Un email sau telefon apărut în altă parte a textului (ex. semnătura unei persoane) se ignoră. Pentru OLX și alte surse cu persoane fizice se aplică filtrarea strictă configurată de admin.
6. Elimină HTML periculos (sanitizare) și păstrează formatarea de bază (liste, paragrafe).
7. Detectează limba (`limba_anunt`).
8. `data_publicarii` = data afișată de sursă. Dacă lipsește, rămâne `null`. Data colectării se reține separat în `prima_colectare`.

## Erori
- Text gol sau neinterpretabil: `PARSE_FAILED` și anunțul merge în revizuire manuală.
- `scor_incredere_extragere` sub prag: `LOW_CONFIDENCE`.

## Criterii de acceptare
- [ ] Niciun câmp `extras` fără `fragment`.
- [ ] Pe setul de test, 0 valori numerice care nu apar în textul sursă.
- [ ] Datele de contact personale nedestinate aplicării nu apar în ieșire.


## Implementare (versiunea curentă)
- **Modul:** `agents/extractor.py`
- Câmpuri canonice cu provenință (`meta_campuri`); experiență, studii, competențe; contact doar din câmp explicit; HTML sanitizat.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
