# AI Act: autoevaluare orientativă

> **Nu este aviz juridic.** Document pregătit de autorul proiectului (cu asistență AI) pentru un proiect de examen. Interpretările sunt din memorie și trebuie verificate în textul oficial al Regulamentului (UE) 2024/1689 (EUR-Lex), în ghidurile Comisiei Europene și de un jurist. Calendarul de aplicare a unor obligații a fost discutat pentru modificare: **verifică situația actuală**.

Stare proiect: sistem de **test**, date **fictive**, fără utilizatori reali și fără surse reale.

## 1. Este „sistem AI”?
Regulamentul definește sistemul AI, pe scurt, ca sistem automatizat care, dintr-o intrare, **deduce** rezultate (recomandări, decizii) cu un anumit grad de autonomie. Ce folosește proiectul:

| Componentă | Natură | Observație |
|---|---|---|
| Agenții din `agents/` | cod Python cu reguli fixe, fără model învățat și fără LLM | probabil în afara definiției, dar de confirmat |
| Scor de potrivire (`site/js/comun.js`) | formulă deterministă cu ponderi fixe, explicată pe criterii | aceeași intrare dă același rezultat |

Incertitudine: dacă proiectul ar adăuga un model de limbaj sau învățare automată (de exemplu extragere sau recomandare cu LLM), încadrarea trebuie refăcută.

## 2. Încadrare pe niveluri de risc

| Nivel | Se aplică? | Motiv |
|---|---|---|
| Practici interzise (art. 5) | **Nu** | fără recunoaștere de emoții, scor social, manipulare, profilare ascunsă |
| Risc ridicat (Anexa III, ocuparea forței de muncă) | **Probabil nu, de verificat** | zona vizează sistemele care plasează anunțuri țintite, filtrează candidaturi sau evaluează candidați pentru angajatori. JobLaȚintă recomandă anunțuri **candidatului**, nu evaluează candidați pentru angajatori (vezi §3) |
| Transparență (art. 50) | **Nu** | fără chatbot și fără conținut generat sau manipulat de AI |
| Alfabetizare AI (art. 4) | **Da, orientativ** | cei care operează sistemul trebuie să înțeleagă limitele lui; documentat în acest repository |

## 3. Reguli de arhitectură care reduc riscul (R11–R16)
Impuse prin `docs/shared/REGULI-OBLIGATORII.md` și verificate de `tests/test_reguli_candidat.py`:
1. AI analizează profilul exclusiv pentru recomandări către candidat.
2. Scorurile sunt vizibile numai candidatului (calcul în browser, fără stocare pe server).
3. Fără clasamente de candidați pentru angajatori.
4. Fără transmitere automată de CV-uri sau scoruri.
5. Candidatul decide unde și când aplică.
6. AI nu respinge și nu elimină persoane dintr-un proces de recrutare.

Aceste reguli sunt exact elementele care ar muta un sistem de recrutare în zona de risc ridicat (evaluare și selecție a persoanelor în numele angajatorilor). **Menținerea lor este condiția** acestei încadrări. Orice parte de angajator, export de profiluri sau filtrare de candidați cere reevaluare.

## 4. Controale existente
- **Supraveghere umană:** anunțurile suspecte sunt aprobate sau respinse manual (panoul de administrare), cu istoric.
- **Explicabilitate:** fiecare scor are explicații pe criterii; criteriile lipsă nu influențează scorul; estimările sunt marcate.
- **Acuratețe și robustețe:** teste automate (20 Python + 6 JS), provenință pe câmpuri, fără date inventate.
- **Jurnalizare:** istoric append-only al modificărilor și jurnal al agenților.
- **Date personale:** profil doar în `localStorage`, șters oricând; vezi `docs/SECURITATE.md`.

## 5. Ce rămâne de făcut (înainte de orice lansare reală)
- [ ] Opinie scrisă a unui jurist privind încadrarea (§2) și GDPR.
- [ ] Verificarea textului în vigoare și a calendarului de aplicare.
- [ ] Politică de confidențialitate și termeni redactați cu un jurist.
- [ ] Dacă se adaugă LLM / învățare automată: reevaluare, documentație tehnică și evaluarea prejudecăților.
- [ ] Dacă se adaugă parte de angajator: reevaluare completă (probabil risc ridicat).
- [ ] Acorduri pentru sursele reale (`docs/CERERE-ACORD.md`).

## 6. Formulare recomandată pentru examen
„Sistem de test cu reguli deterministe, conceput să rămână în afara categoriei de risc ridicat prin reguli de arhitectură verificabile; încadrarea este o autoevaluare orientativă, care necesită validare juridică înainte de lansare.”
