---
name: agent-duplicate-checker
description: Identifică anunțurile duplicate din aceeași sursă sau din surse diferite, le grupează și alege anunțul principal afișat, fără să șteargă nimic.
---

# AGENT DUPLICATE CHECKER

## Rol
Previne afișarea aceluiași post de mai multe ori. **Nu șterge niciodată.** Grupează anunțurile (`grup_duplicate_id`) și marchează unul ca principal.

## Tipuri de duplicate
1. **Exact, aceeași sursă:** același `(sursa_id, id_extern)` sau `(sursa_id, url_canonic)`. E același anunț: actualizare, nu inserare nouă.
2. **Repostare, aceeași sursă:** același angajator, titlu și conținut, alt ID (angajatorul l-a republicat). Se leagă de cel vechi.
3. **Cross-sursă:** același post publicat pe eJobs, BestJobs și pe site-ul angajatorului.
4. **Similar, dar distinct:** același angajator, același titlu, **orașe diferite** sau **perioade diferite**. **Nu** e duplicat, dar se poate marca drept „poziții similare”.

## Metodă
1. Cheie exactă (tipul 1): potrivire directă în bază.
2. Blocare candidați: același `angajator_id` (sau nume normalizat) + aceeași `localitate_siruta` (sau ambele remote) + fereastră de timp (ex. ±30 zile).
3. Similaritate între candidați:
   - titlu normalizat (similaritate de șiruri);
   - descriere (MinHash / SimHash sau embeddings);
   - salariu (dacă ambele îl au, trebuie să fie compatibile).
4. Scor combinat:
   - ≥ prag_sigur (ex. 0,92): duplicat, legare automată;
   - între prag_posibil și prag_sigur: `posibil_duplicat`, la revizuire manuală;
   - sub prag_posibil: anunțuri distincte.

## Alegerea anunțului principal
În ordine:
1. Site-ul oficial al angajatorului sau o sursă de tip parteneriat.
2. Sursa cu `prioritate_dedup` mai mare (configurabilă).
3. Anunțul cu mai multe câmpuri completate (în special salariu).
4. Anunțul publicat mai recent sau verificat mai recent.

Celelalte surse apar pe pagina anunțului ca „Publicat și pe: …”, cu linkurile lor.

## Reguli
- Când principalul expiră, dar alt membru al grupului e activ, principalul se schimbă și anunțul rămâne vizibil.
- Informațiile diferite între surse (ex. salariu doar pe una) **nu** se combină automat într-un singur anunț afișat fără marcarea provenienței fiecărui câmp. De confirmat (vezi `INTREBARI.md`).
- Orice legare sau dezlegare se scrie în istoric. Adminul poate despărți grupuri.

## Ieșire
```json
{ "anunt_id": "...", "grup_duplicate_id": "...", "este_principal_in_grup": false,
  "tip": "exact | repostare | cross_sursa | posibil_duplicat | distinct",
  "scor": 0.95, "potrivit_cu": ["anunt_id_1"] }
```

## Criterii de acceptare
- [ ] Rularea de două ori pe aceleași date nu creează grupuri noi.
- [ ] Anunțurile aceluiași angajator în orașe diferite nu sunt unite.
- [ ] Niciun anunț nu e șters.


## Implementare (versiunea curentă)
- **Modul:** `agents/duplicates.py`
- Duplicat sigur ≥ 0,80, posibil ≥ 0,65; compară angajator+titlu+oraș+text; alt oraș ≠ duplicat; alege principalul după prioritatea sursei, apoi vechime; nu șterge.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
