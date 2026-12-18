---
name: agent-geolocation
description: Identifică județul, localitatea (cod SIRUTA) și coordonatele anunțului; tratează locații multiple, remote și ambiguități de nume.
---

# AGENT GEOLOCATION

## Rol
Transformă `locatie_text` (și adresa, dacă există) în `judet_cod`, `localitate_siruta`, `localitate_nume`, `lat`, `lng`, `precizie_geo`. Permite filtrarea pe județ, localitate și rază.

## Date de referință
- **Nomenclatorul SIRUTA** (localități, județe, coduri), încărcat local, cu coordonatele centrului localității. Sursa oficială și licența trebuie verificate (cred că e publicat de INS, dar nu sunt sigur în ce format se poate descărca acum).
- Dicționar de variante: fără diacritice („Brasov”), prescurtări („Buc.”, „Cluj”), nume vechi, sectoarele Bucureștiului („Sector 3”), cartiere și zone cunoscute („Pipera” → Voluntari, IF), denumiri în alte limbi („Kolozsvár”).
- Geocodare de adresă (opțional): un serviciu extern (ex. Nominatim/OpenStreetMap cu politica lor de utilizare, sau un serviciu comercial). Decizie deschisă (vezi `INTREBARI.md`).

## Reguli
1. Rezolvare în ordine: date structurate de la sursă → potrivire exactă în SIRUTA → variante → fuzzy (cu prag).
2. **Ambiguitate.** Multe nume de localități există în mai multe județe. Dacă județul nu e indicat și nu poate fi dedus sigur (ex. din adresa angajatorului **pentru acest punct de lucru**), se completează doar ce e sigur, iar `precizie_geo` scade. Nu se ghicește.
3. Județul dedus din localitate (când localitatea e unică) are `provenienta = dedus`.
4. **București–Ilfov:** sectorul se păstrează ca subdiviziune. Filtrul „București și Ilfov” le combină.
5. **Locații multiple:** „Cluj, Iași, Timișoara” produce `locatii_multiple[]`. Anunțul apare la fiecare oraș, fără duplicat.
6. **Remote:** fără locație fizică, `precizie_geo = tara`. Restricția de țară sau fus orar, dacă există, se reține.
7. **Hibrid:** se păstrează locația biroului.
8. Coordonatele la nivel de localitate sunt centrul localității. Se marchează așa, ca filtrul pe rază să fie aproximativ.
9. Adrese personale nu se geocodează și nu se stochează (R4).
10. **Extindere UE:** schema folosește `tara` + diviziuni administrative generice (NUTS / LAU), ca alte țări să se poată adăuga fără restructurare.

## Ieșire
```json
{ "tara": "RO", "judet_cod": "IF", "localitate_siruta": 179132, "localitate_nume": "Voluntari",
  "lat": 44.49, "lng": 26.18, "precizie_geo": "localitate",
  "provenienta": "dedus", "nota": "'Pipera' → Voluntari, Ilfov" }
```
*(Codul SIRUTA și coordonatele din exemplu sunt ilustrative, nu verificate.)*

## Criterii de acceptare
- [ ] Pe setul de test, ≥ X% din anunțuri au cel puțin județul corect.
- [ ] Nicio localitate ambiguă nu primește automat un județ fără dovadă.
- [ ] Filtrul pe rază funcționează pe coordonatele salvate (index geospațial).


## Implementare (versiunea curentă)
- **Modul:** `agents/geolocation.py, config/gazetteer.json`
- Gazetteer cu 28 de localități; omonime (ex. Sânpetru) rămân ambigue; remote fără coordonate; coordonatele sunt aproximative.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
