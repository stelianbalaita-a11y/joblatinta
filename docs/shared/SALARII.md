---
name: salarii
description: Benzile salariale configurabile și regulile stricte de tratare net/brut în JobLaȚintă.
---

# Salarii: benzi și reguli

## 1. Benzi salariale (configurabile)

Se stochează în tabelul `benzi_salariale`, se editează din panoul de administrare și se aplică pe **net lunar în RON**.

| ID | Etichetă | Min (inclusiv) | Max (exclusiv) |
|---|---|---|---|
| `sub_3000` | Sub 3.000 lei net | — | 3.000 |
| `3000_4000` | 3.000–4.000 lei net | 3.000 | 4.000 |
| `4000_5000` | 4.000–5.000 lei net | 4.000 | 5.000 |
| `5000_6000` | 5.000–6.000 lei net | 5.000 | 6.000 |
| `6000_8000` | 6.000–8.000 lei net | 6.000 | 8.000 |
| `8000_10000` | 8.000–10.000 lei net | 8.000 | 10.000 |
| `peste_10000` | Peste 10.000 lei net | 10.000 | — |
| `negociabil` | Salariu negociabil | sursa spune explicit „negociabil” | |
| `nepublicat` | Salariu nepublicat | niciun salariu în sursă | |

**Interval care traversează mai multe benzi** (ex. 4.500–7.000): anunțul apare în **toate** benzile atinse de interval. Alternativ, numai după minim sau după medie. De confirmat (vezi `INTREBARI.md`).

**Salariu doar estimat** (brut→net): apare în bandă cu eticheta „estimat”. Utilizatorul poate exclude estimările din filtru.

## 2. Reguli net/brut

1. Valoarea din sursă se stochează neschimbată (`salariu_min_sursa`, `salariu_max_sursa`, `tip_salariu`).
2. `tip_salariu = net` sau `brut` **doar** dacă sursa folosește explicit termenul („net”, „brut”, „în mână”, „gross”, „net salary”). Altfel e `necunoscut`.
3. Dacă `tip_salariu = necunoscut`, salariul se afișează exact ca în sursă, cu mențiunea „net/brut nespecificat”. Nu se convertește. Apare în benzi doar dacă adminul permite (implicit: nu).
4. Conversia brut→net:
   - folosește tabelul `reguli_fiscale` versionat, cu dată de intrare în vigoare (contribuții, impozit, deduceri, excepții sectoriale);
   - salvează `salariu_estimare = {metoda, ipoteze[], versiune_reguli_fiscale}`;
   - ipotezele minime afișate: „fără persoane în întreținere”, „fără scutiri sectoriale”, „normă întreagă”, „reguli fiscale valabile la data X”.
5. **Excepții sectoriale.** Anumite domenii (de exemplu IT, construcții, agricultură/industrie alimentară) au avut regimuri fiscale speciale. Cred că acestea s-au modificat sau au fost eliminate parțial în 2023–2025, dar nu sunt sigur de situația actuală. Reguli fiscale exacte trebuie confirmate de un contabil sau din legislația oficială înainte de lansare și actualizate anual. **Nu se scriu fix în cod**, ci în tabelul `reguli_fiscale`.
6. Monedă străină: conversia în RON folosește cursul BNR din ziua verificării, cu `data_curs_valutar` salvată. Rezultatul e marcat „estimat (curs BNR din data X)”.
7. Salariu pe oră sau pe zi: conversia în lunar folosește o ipoteză explicită de ore lucrate pe lună. Rezultatul e marcat „estimat”.
8. Valorile suspecte (ex. 50 lei/lună, 500.000 lei/lună, min > max) primesc `stare_verificare = suspect` și merg la revizuire. Nu se corectează automat.

## 3. Ce NU se face
- Nu se deduce salariul din anunțuri similare.
- Nu se afișează „salariu mediu pentru acest post” ca și cum ar fi al anunțului. Statisticile agregate apar separat, clar etichetate.
