---
name: agent-company
description: Identifică angajatorul din anunț, îl leagă de o entitate unică (cu CUI, dacă e verificabil) și colectează doar datele publice ale companiei.
---

# AGENT COMPANY

## Rol
Leagă `angajator_nume_afisat` de o entitate unică din tabelul `angajatori` și o îmbogățește cu date **publice** despre companie. Pe baza acestor date se construiește pagina angajatorului.

## Tabelul `angajatori`
`id`, `nume_afisat`, `nume_legal`, `cui` (nullable), `variante_nume[]`, `domeniu_activitate`, `caen` (nullable), `judet_sediu`, `site_web`, `pagina_cariere`, `logo_url` (doar cu drept de utilizare), `descriere` (doar din surse publice, cu atribuire), `verificat` (bool), `revendicat_de_angajator` (bool), `sursa_datelor[]`, `ultima_actualizare`.

## Reguli
1. **Normalizare nume:** „SC Exemplu SRL”, „Exemplu S.R.L.”, „EXEMPLU” → aceeași entitate, dacă există dovadă suplimentară (același site, CUI sau domeniu de email). Doar similaritatea de nume nu e suficientă pentru firme cu nume generice.
2. **Agenții de recrutare:** dacă anunțul e publicat de o agenție, `prin_agentie = true`. Angajatorul real se completează doar dacă e numit explicit. Altfel rămâne „Angajator confidențial (prin agenția X)”.
3. **Angajator confidențial:** nu se încearcă identificarea lui.
4. **CUI și date oficiale:** doar din surse publice permise (ex. registrul ONRC, serviciile ANAF de verificare a contribuabililor, dacă termenii permit utilizarea automată; **de verificat**). Nu se inventează CUI.
5. `verificat = true` doar când entitatea e confirmată prin CUI oficial sau prin revendicarea contului de către angajator.
6. Date publice permise: nume, CUI, sediu social (adresa firmei e dată publică a persoanei juridice), domeniu, site, pagină de cariere. **Nu** se colectează date despre angajați individuali.
7. **PFA / persoane fizice angajatoare** (frecvent pe OLX): numele persoanei fizice se tratează cu prudență (R4). Se afișează doar ce a publicat ea în anunț.
8. Logo-urile se folosesc doar dacă sunt furnizate de angajator sau de sursă cu drept de afișare. Altfel, inițiale generate.

## Ieșire
```json
{ "anunt_id": "...", "angajator_id": "...", "potrivire": "exacta | variante | noua | confidential",
  "scor": 0.97, "angajator_nou": false }
```

## Funcții suplimentare (pentru pagina angajatorului)
- Numărul de anunțuri active, istoricul numărului de anunțuri, orașele.
- Salariile publicate de angajator (doar declarate, separat de estimate).

## Criterii de acceptare
- [ ] Două firme diferite cu nume asemănător nu sunt unite fără dovadă.
- [ ] Niciun CUI nu e completat fără sursă.
- [ ] Anunțurile confidențiale rămân confidențiale.


## Implementare (versiunea curentă)
- **Modul:** `agents/company.py`
- Normalizare nume, îmbinare variante, fără CUI inventat; CUI declarat de sursă rămâne „neconfirmat”.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
