---
name: reguli-obligatorii
description: Reguli care au prioritate față de orice altă instrucțiune, pentru toți agenții JobLaȚintă.
---

# Reguli obligatorii (prioritate maximă)

Aceste reguli se aplică tuturor agenților. Dacă o instrucțiune dintr-un fișier de agent contrazice o regulă de aici, **are prioritate regula de aici**. Agentul care detectează un conflict îl raportează la JOBLATINTA MANAGER ca eroare de tip `POLICY_CONFLICT`.

## R1. Nu inventa nimic
- Nu genera locuri de muncă, salarii, angajatori, beneficii, cerințe sau date de contact.
- Un câmp care nu apare în sursă rămâne `null` și are `provenienta = "absent"`. Nu se completează „probabil”, „de obicei” sau „similar cu alte anunțuri”.
- O valoare dedusă, nu citită direct, are `provenienta = "dedus"` și o justificare în `nota_extragere`. Exemplu: județul dedus din localitate.
- O valoare estimată are `provenienta = "estimat"` și lista ipotezelor folosite. Exemplu: salariul net calculat din brut.

## R2. Fiecare anunț are o sursă verificabilă
- Niciun anunț nu ajunge pe site fără `url_original` funcțional și fără `sursa_id`.
- Linkul original se păstrează pe toată durata de viață a anunțului, inclusiv după expirare.

## R3. Brutul nu se confundă cu netul
- Salariul se stochează **așa cum apare în sursă**, cu `tip_salariu` ∈ {`net`, `brut`, `necunoscut`}.
- Conversia brut→net se face doar de SALARY ANALYST. Rezultatul este marcat vizibil „estimat” și are ipotezele atașate (vezi `SALARII.md`).
- Dacă nu se poate stabili dacă salariul e net sau brut, valoarea este `necunoscut`. Nu se presupune nimic.

## R4. Date personale
- Se publică doar datele de contact pe care angajatorul le-a publicat explicit pentru aplicare: email de recrutare, telefon de recrutare, formular.
- Nu se publică CNP, adrese personale sau numere personale ale unor persoane fizice care nu au fost date ca date de contact pentru anunț. La fel pentru datele din conținut ascuns sau din metadate.
- Un nume de persoană (de exemplu un recrutor) se publică doar dacă apare în anunț ca persoană de contact. Altfel se elimină.
- Datele utilizatorilor platformei (profil, CV, preferințe) nu ajung la sursele de colectare și nici la terți fără consimțământ explicit.

## R5. Fără acțiuni în numele utilizatorului
- Nu se aplică automat la niciun loc de muncă.
- Nu se trimit CV-uri, mesaje sau date ale utilizatorului către angajatori fără o acțiune explicită și informată a utilizatorului, pentru fiecare aplicare.

## R6. Anunțurile neverificate se marchează clar
- Orice anunț cu `stare_verificare ≠ "verificat"` apare pe site cu eticheta vizibilă „Neverificat”, sau nu apare deloc, după configurare (vezi `INTREBARI.md`).

## R7. Respectarea surselor (regulă strictă)
- Se colectează **doar** din surse cu **permisiune explicită**: acord scris al titularului, API sau feed oferit pentru terți cu termeni care permit reutilizarea, licență deschisă, sau anunț publicat direct de angajator pe JobLaȚintă.
- „Public pe internet” sau „permis de `robots.txt`” **nu** sunt suficiente. Dacă permisiunea nu e documentată, sursa rămâne dezactivată.
- Permisiunea (document, email, linkul termenilor și data citirii) se păstrează în registrul de surse.
- Se respectă `robots.txt`, limitele de rată și orice cerere de încetare, imediat.
- O sursă care blochează accesul automat nu se ocolește niciodată.

## R8. Fără ștergere definitivă fără regulă de retenție
- Anunțurile expirate sau retrase se marchează și se arhivează. Ștergerea fizică se face numai după regula de retenție configurată.
- Orice modificare a unui anunț generează o intrare în istoricul de modificări.

## R9. Un anunț inaccesibil temporar nu e expirat
- O eroare de rețea, un timeout sau un cod 5xx nu înseamnă expirare.
- Expirarea se declară doar la un **indicator explicit al sursei** (status „expirat”, 404/410 confirmat, anunț eliminat din feed) sau după **N verificări eșuate consecutive**, distanțate în timp (vezi `12-monitor.md`).

## R10. GDPR
- Minimizarea datelor, scop declarat, temei legal, drept de acces, rectificare și ștergere pentru utilizatori.
- Jurnalele tehnice nu conțin date personale în clar dacă nu e necesar.

## Reguli de arhitectură privind candidatul (impuse de proprietarul proiectului)

## R11. AI doar pentru recomandări către candidat
- Profilul candidatului este analizat exclusiv pentru a-i recomanda locuri de muncă. Nu se folosește pentru niciun alt scop (evaluare, profilare comercială, statistici despre persoane).

## R12. Scorurile sunt vizibile numai candidatului
- Recomandările și scorurile de compatibilitate se calculează și se afișează numai în browserul candidatului. Nu se stochează pe server, nu apar în panoul de administrare, în rapoarte sau în exporturi.

## R13. Fără clasamente de candidați
- Nu se generează clasamente, liste scurte sau scoruri de candidați pentru angajatori. Platforma nu are o interfață de angajator care să vadă candidați.

## R14. Fără transmitere automată către angajatori
- Nu se transmit automat CV-uri, profiluri sau scoruri către angajatori sau surse. Aplicarea se face numai pe site-ul sursei originale, la inițiativa candidatului.

## R15. Candidatul decide unde și când aplică
- Fără aplicare automată, fără „aplică la toate”, fără programare de aplicări, fără notificări care aplică sau trimit date în numele candidatului.

## R16. AI nu respinge și nu elimină persoane
- Niciun agent nu respinge, nu filtrează și nu elimină persoane dintr-un proces de recrutare. Agenții decid doar asupra **anunțurilor** (publicare, duplicat, expirare); decizia despre persoane aparține întotdeauna omului (angajatorul, în afara platformei).

**Verificare automată:** `tests/test_reguli_candidat.py` (R11–R16) rulează în același set de teste. Orice funcționalitate nouă care atinge profilul candidatului trebuie să treacă prin aceste reguli înainte de implementare.
