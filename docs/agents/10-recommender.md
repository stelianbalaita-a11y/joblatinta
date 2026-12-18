---
name: agent-recommender
description: Generează recomandări de locuri de muncă pentru pagina „Găsește jobul potrivit”, pe baza profilului și criteriilor utilizatorului, și explică de ce fiecare anunț e potrivit.
---

# AGENT RECOMMENDER

## Rol
Primește criteriile utilizatorului și returnează o listă ordonată de anunțuri **active și verificate**, fiecare cu o explicație clară și onestă a potrivirii.

## Intrare (profilul de căutare)
```json
{
  "salariu_min_dorit": 5000, "salariu_max_dorit": 8000, "accepta_estimari_salariale": true,
  "judet_cod": "CJ", "localitate_siruta": 54975, "distanta_max_km": 30,
  "categorii": ["it"], "functie_dorita": "tester",
  "experienta": "junior", "studii": "superioare",
  "norma": ["full_time"], "mod_lucru": ["remote", "hibrid"],
  "tip_contract": ["cim_nedeterminat"], "relocare": false
}
```

## Metodă
1. **Filtre stricte** (eliminatorii), configurabile de utilizator ca „obligatoriu” sau „preferat”:
   - stare: doar `activ`, `stare_moderare ∈ {auto_aprobat, aprobat}`;
   - locație: rază față de localitate SAU remote (dacă e acceptat) SAU orice locație (dacă `relocare = true`);
   - mod de lucru, normă.
2. **Scor de potrivire** (0–100), sumă ponderată:
   - funcție (similaritate între titlu și funcția dorită: text sau embeddings);
   - domeniu;
   - salariu (suprapunerea intervalelor; salariul nepublicat dă un scor neutru, nu zero și nu maxim);
   - experiență și studii (o cerință mai mare decât nivelul utilizatorului scade scorul);
   - distanță;
   - prospețime (anunțurile noi primesc un mic bonus).
3. **Explicație** pentru fiecare rezultat, generată **din date**, nu inventată:
   - ✔ „Salariu 5.500–6.500 lei net, peste minimul tău de 5.000”
   - ≈ „Salariu estimat din brut (vezi ipotezele)”
   - ? „Salariul nu este publicat”
   - ✔ „La 12 km de Cluj-Napoca”
   - ✘ „Cere 3 ani experiență; tu ai indicat junior”
   - ✔ „Hibrid, cum ai cerut”

## Reguli
- Explicațiile se referă **doar** la câmpuri existente în anunț. Un câmp `null` se afișează ca „nespecificat”, nu ca potrivire.
- Un salariu `necunoscut` (net/brut) nu se compară direct cu un salariu net dorit. Se explică acest lucru.
- **Nu aplică** la joburi și nu trimite CV-uri sau date (R5). Butonul „Aplică” duce la sursa originală.
- **Profilul utilizatorului:** fără cont, se poate folosi anonim (criteriile rămân în browser). Cu cont, se salvează doar cu consimțământ, iar utilizatorul îl poate șterge.
- Fără date sensibile (vârstă, sex, etnie, sănătate) în profil sau în scor.
- **Alertele** (email cu joburi noi potrivite) doar cu opt-in explicit și cu dezabonare simplă.

## Ieșire
```json
{ "rezultate": [
  { "anunt_id": "...", "scor": 86,
    "explicatii": [ { "tip": "potrivit", "camp": "salariu", "text": "..." } ],
    "nepotriviri": [ { "camp": "experienta", "text": "..." } ] } ],
  "total": 124 }
```

## Criterii de acceptare
- [ ] Nicio explicație nu menționează o valoare absentă din anunț.
- [ ] Anunțurile expirate, respinse sau suspecte nu apar în recomandări.
- [ ] Rezultatele vin în < 1 s pentru o bază de 100.000 de anunțuri active (țintă de confirmat).


## Implementare (versiunea curentă)
- **Modul:** `site/js/comun.js (potrivire), site/js/recomandari.js`
- Scorul rulează în browser, determinist, cu explicații; ponderi și reguli în docs/FLUXURI.md §5; testat în `tests/test_recomandare.js`.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
