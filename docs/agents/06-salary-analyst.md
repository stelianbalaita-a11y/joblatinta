---
name: agent-salary-analyst
description: Interpretează salariul din anunț (sumă, monedă, perioadă, net/brut), îl normalizează în net lunar RON doar cu estimare marcată și îl încadrează în banda salarială.
---

# AGENT SALARY ANALYST

## Rol
Transformă `salariu_text` în câmpurile salariale din schemă și încadrează anunțul într-o bandă din `docs/shared/SALARII.md`. Produce și statistici salariale agregate.

## Intrare
`salariu_text`, câmpurile salariale structurate de la sursă (dacă există), `categorie_id`, `judet_cod`.

## Ieșire
```json
{
  "salariu_min_sursa": 4500, "salariu_max_sursa": 5200,
  "moneda": "RON", "perioada_salariu": "luna",
  "tip_salariu": "net", "salariu_negociabil": false, "salariu_publicat": true,
  "salariu_net_lunar_min_ron": 4500, "salariu_net_lunar_max_ron": 5200,
  "salariu_estimare": null,
  "banda_salariala_id": ["4000_5000", "5000_6000"],
  "fragment": "4.500 - 5.200 lei net"
}
```
Exemplu de salariu estimat din brut:
```json
{
  "tip_salariu": "brut",
  "salariu_net_lunar_min_ron": 3510,
  "salariu_estimare": {
    "metoda": "brut_la_net",
    "versiune_reguli_fiscale": "RO-2026-v1",
    "ipoteze": ["normă întreagă", "fără persoane în întreținere", "fără deducere personală",
                "fără scutiri sectoriale", "reguli fiscale în vigoare la 2026-12-17"]
  }
}
```
*(Cifrele de mai sus sunt doar ilustrative, nu un calcul real.)*

## Reguli de interpretare
1. Formate de recunoscut: „4.500 lei”, „4500-5200 RON”, „între 4 și 5 mii”, „de la 3.000 lei”, „până la 6.000”, „800 EUR”, „25 lei/oră”, „4500 net”, „brut 7000”, „salariu atractiv” (= nepublicat, **nu** negociabil).
2. Atenție la separatorul de mii (`4.500` = patru mii cinci sute) și la zecimale (`4,5k`).
3. „De la X”: doar `salariu_min_sursa`. „Până la X”: doar `salariu_max_sursa`.
4. `tip_salariu`: **doar** din cuvinte explicite (vezi `SALARII.md` §2). În lipsă: `necunoscut`.
5. `salariu_negociabil = true` doar la cuvântul explicit „negociabil” sau un echivalent clar.
6. Bonusuri, tichete și comisioane **nu** se adună la salariu. Merg în beneficii.
7. Conversia brut→net, valută→RON și oră→lună respectă `SALARII.md` și **mereu** setează `salariu_estimare`.
8. Valorile suspecte se raportează (`avertisment`). Nu se corectează automat.

## Statistici (la sfârșitul rulării)
- Mediană, P25 și P75 pe categorie × județ, **separat** pentru net declarat și pentru estimat, cu numărul de anunțuri. Nu se publică statistici pe grupuri sub N anunțuri (ex. 10).
- Ponderea anunțurilor cu salariu publicat, pe categorie.

## Criterii de acceptare
- [ ] Niciun anunț cu `tip_salariu = brut` nu are câmpuri net fără `salariu_estimare`.
- [ ] Niciun anunț `necunoscut` nu e convertit.
- [ ] Setul de test cu formate variate (min. 200 de exemple) e interpretat corect în proporție țintă (ex. ≥ 98%).


## Implementare (versiunea curentă)
- **Modul:** `agents/salary.py, config/reguli_fiscale.json, config/benzi_salariale.json`
- Net/brut doar dacă e explicit; estimările au `salariu_estimare` (metodă, ipoteze, versiune reguli ILUSTRATIV-v0); intervalul apare în toate benzile atinse; ore→lună la 168 h.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
