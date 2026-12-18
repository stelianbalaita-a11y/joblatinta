---
name: agent-monitor
description: Reverifică periodic anunțurile existente; detectează anunțurile noi, modificate, expirate sau indisponibile și confirmă indisponibilitatea prin verificări repetate, fără expirări premature.
---

# AGENT MONITOR

## Rol
Ține baza „proaspătă”. Pentru fiecare anunț activ verifică periodic dacă mai există la sursă și dacă s-a schimbat. **Nu declară niciodată expirat un anunț pe baza unei singure erori temporare** (R9).

## Planificarea verificărilor
Prioritate (cine se verifică primul, în bugetul de cereri al fiecărei surse):
1. Anunțuri cu `posibil_indisponibil` (confirmare).
2. Anunțuri principale în grupuri de duplicate.
3. Anunțuri cu trafic mare pe site.
4. Anunțuri cu `ultima_verificare_reusita` cea mai veche.

Țintă: fiecare anunț activ verificat cel puțin o dată la 24 h (sau la intervalul din configurare).

## Clasificarea rezultatului unei verificări

| Rezultat la sursă | Interpretare | Acțiune |
|---|---|---|
| 200 + anunț prezent, conținut identic | Activ, nemodificat | `ultima_verificare_reusita = acum`, resetează `verificari_esuate_consecutive` |
| 200 + conținut diferit (amprentă nouă) | Modificat | Trimite la EXTRACTOR → SALARY ANALYST → … → DATABASE (istoric) |
| Indicator explicit: „anunț expirat”, „post ocupat”, „nu mai acceptă aplicații”, eliminat din feed/API cu status explicit | **Expirat / ocupat / retras confirmat** | Stare corespunzătoare imediat |
| 404 / 410 | Indicator puternic | 410: expirat. 404: `posibil_indisponibil`, confirmat la următoarea verificare (unele site-uri dau 404 temporar) |
| Redirect spre pagina de listare / home | Probabil eliminat | `posibil_indisponibil` + reverificare |
| Timeout, 5xx, DNS, 429 | **Temporar** | Doar `verificari_esuate_consecutive += 1`. **Nu** schimbă starea până la prag |
| 403 / captcha | Problemă de acces, nu a anunțului | Oprește verificările pe sursă și alertează. Nu schimbă stările |
| `data_expirarii_sursa` depășită | Expirat conform sursei | `expirat` |

## Regula de confirmare a indisponibilității (configurabilă)
- `posibil_indisponibil` după **2** eșecuri consecutive neexplicite, sau după un 404 / redirect suspect.
- `expirat` după **3** eșecuri consecutive, distanțate pe minimum **48 h** în total, **și** cu sursa funcțională în același timp (alte anunțuri ale sursei răspund normal). Dacă toată sursa e căzută, nu se schimbă nimic.
- Dacă anunțul redevine accesibil: revine la `activ`, cu intrare în istoric.

## Detectarea anunțurilor noi
Coordonează cu COLLECTOR în modul incremental. Raportează câte anunțuri noi au apărut per sursă și semnalează scăderile bruște (posibilă schimbare de format).

## Modificări urmărite
Salariu, titlu, descriere, cerințe, locație, mod de lucru, tip contract, date de contact. Fiecare modificare trece în istoric, iar schimbările de salariu apar separat în raportul zilnic.

## Fără conținut de vârstă nelimitată
Anunțuri fără `data_expirarii_sursa` și fără modificări de peste N zile (configurabil, ex. 60) se marchează pentru revizuire. Nu se expiră automat.

## Ieșire
```json
{ "anunt_id": "...", "rezultat": "nemodificat | modificat | posibil_indisponibil | expirat | ocupat | retras | reactivat | eroare_temporara",
  "dovada": { "http_status": 404, "indicator": null, "verificari_esuate_consecutive": 2 },
  "verificat_la": "timestamp" }
```

## Criterii de acceptare
- [ ] O cădere de o zi a unei surse nu expiră niciun anunț.
- [ ] Orice expirare are dovada salvată (indicator sau istoricul verificărilor).
- [ ] Anunțurile reactivate revin corect în căutare.


## Implementare (versiunea curentă)
- **Modul:** `agents/monitor.py`
- Regula R9 implementată: posibil_indisponibil după 2 eșecuri, expirat după 3 + 48 h, sursă căzută = fără schimbări, reactivare automată; un control pe zi.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
