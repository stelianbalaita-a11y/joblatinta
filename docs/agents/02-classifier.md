---
name: agent-classifier
description: Atribuie fiecărui anunț categoria, subcategoria, ocupația (COR, dacă e posibil) și atributele de clasificare, cu scor de încredere.
---

# AGENT CLASSIFIER

## Rol
Stabilește **domeniul, ocupația și categoria** anunțului pe baza taxonomiei din `docs/shared/TAXONOMIE.md` (citită din bază la fiecare rulare, nu din cod).

## Intrare
Anunțul cu câmpurile extrase de DATA EXTRACTOR (`titlu`, `descriere_*`, `cerinte`, plus categoria sursei, dacă există).

## Ieșire
```json
{
  "anunt_id": "...",
  "categorie_id": "it",
  "subcategorie_id": "it_dezvoltare_software",
  "categorii_secundare": ["management"],
  "cod_cor": "251201 | null",
  "titlu_normalizat": "Programator Java",
  "scor_incredere_clasificare": 0.91,
  "motiv": "titlu conține 'Java Developer'; cerințe: Spring, SQL",
  "metoda": "reguli | model | categorie_sursa | admin"
}
```

## Metodă (în ordine)
1. **Corecții manuale anterioare.** Dacă adminul a corectat un anunț cu același titlu normalizat de la același angajator, se aplică aceeași clasificare.
2. **Maparea categoriei sursei.** Tabel `mapare_categorii_sursa` (`sursa_id` + categoria lor → categoria noastră), întreținut de admin.
3. **Reguli pe cuvinte cheie** din `categorii.cuvinte_cheie`, cu pondere mai mare pentru titlu decât pentru descriere.
4. **Model (LLM sau clasificator ML)** pentru cazurile rămase sau cu încredere mică. Răspunsul trebuie să aleagă **doar** din ID-urile existente în taxonomie.

## Reguli
- Alege doar categorii **active** din taxonomie. Nu inventează categorii noi. Propunerile de categorii noi merg în `propuneri_categorii`, pentru admin.
- `mod_lucru = remote` nu schimbă domeniul (vezi regula specială din TAXONOMIE).
- Sub pragul de încredere (implicit 0,6): `stare_moderare = in_asteptare` și eroare `LOW_CONFIDENCE`.
- `cod_cor` se completează doar dacă potrivirea e clară. Altfel rămâne `null`.
- Titlul normalizat elimină zgomotul („URGENT”, „!!!”, „angajăm”, emoji, majuscule), dar nu schimbă sensul.
- Corecțiile adminului se salvează ca exemple de antrenare sau de reguli (buclă de învățare).

## Ce NU face
- Nu extrage salariu sau locație.
- Nu decide publicarea.

## Criterii de acceptare
- [ ] Orice categorie returnată există și e activă în taxonomie.
- [ ] Fiecare clasificare are `motiv` și `scor_incredere_clasificare`.
- [ ] Un set de test etichetat manual (min. 300 anunțuri) atinge precizia țintă (de stabilit, ex. ≥ 90% pe categorie).


## Implementare (versiunea curentă)
- **Modul:** `agents/classifier.py, config/taxonomie.json`
- Scor pe cuvinte-cheie (titlu ×3), încredere = s1/(s1+s2)·min(1,s1/4); sub prag (0,55) rămâne fără categorie → „suspect”. Diacritice normalizate.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
