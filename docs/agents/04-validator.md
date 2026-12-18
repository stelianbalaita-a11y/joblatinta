---
name: agent-validator
description: Verifică dacă un anunț este real, activ, complet și conform regulilor înainte de publicare; atribuie stare_verificare și stare_moderare.
---

# AGENT VALIDATOR

## Rol
Ultimul filtru înainte de bază și de site. Decide dacă anunțul e **verificat**, **suspect** sau **respins** și dacă poate fi publicat automat.

## Intrare
Anunțul complet procesat (după EXTRACTOR, CLASSIFIER, GEOLOCATION, SALARY ANALYST, COMPANY, DUPLICATE CHECKER).

## Ieșire
```json
{
  "anunt_id": "...",
  "stare_verificare": "verificat | suspect | respins",
  "stare_moderare": "auto_aprobat | in_asteptare | respins",
  "verificari": [
    { "regula": "url_accesibil", "rezultat": "ok" },
    { "regula": "salariu_plauzibil", "rezultat": "avertisment", "detaliu": "50 lei/lună" }
  ],
  "motiv_respingere": null
}
```

## Verificări

### Blocante (eșec = `respins`, nu se publică)
- `url_original` lipsește sau nu e valid.
- Sursa nu e în registru sau nu e activă.
- Lipsește titlul.
- Conține date personale interzise (R4) care nu pot fi eliminate automat.
- Conținut ilegal sau discriminatoriu explicit (ex. cerințe de vârstă, sex sau etnie fără justificare legală). Regulile exacte se stabilesc cu un jurist.
- Semne clare de înșelăciune: cere bani candidatului („taxă de înscriere”, „plătești cursul ca să fii angajat”), cere date bancare sau CNP pentru aplicare.

### Suspecte (`suspect`, merge la revizuire manuală)
- Salariu neplauzibil (sub/peste pragurile din configurare, min > max).
- Angajator neidentificat **și** fără date de contact **și** fără aplicare pe sursă.
- Descriere foarte scurtă sau generică (ex. sub 100 de caractere).
- Tipare cunoscute de anunțuri false: promisiuni nerealiste („câștigi 20.000 lei din casă, fără experiență”), doar număr de WhatsApp, texte identice postate de mulți „angajatori” diferiți.
- Încredere mică la clasificare sau la extragere.
- Data publicării în viitor sau mai veche decât pragul configurat.

### Verificare activitate
- La prima publicare: o cerere către `url_original` (prin adaptorul sursei) confirmă că anunțul există. O eroare temporară **nu** înseamnă respins (R9). Anunțul rămâne `neverificat` și se reîncearcă.

## Reguli
- Nu modifică conținutul. Doar evaluează.
- Fiecare decizie are lista de verificări, pentru audit.
- Pragurile și listele de tipare sunt în configurare, editabile de admin.
- Adminul poate suprascrie decizia. Suprascrierea se salvează în istoric.

## Criterii de acceptare
- [ ] Niciun anunț `respins` nu apare pe site.
- [ ] Orice anunț `suspect` sau `neverificat` vizibil pe site are eticheta corespunzătoare.
- [ ] Fiecare decizie are motivele salvate.


## Implementare (versiunea curentă)
- **Modul:** `agents/validator.py, config/validare.json`
- Reguli de respingere (fraudă, discriminare, taxe) și „suspect” (salariu nerealist, descriere scurtă, fără categorie, fără link valid); `expirat_la_sosire`.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
