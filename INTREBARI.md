# Întrebări deschise – JobLaȚintă

Răspunde direct sub fiecare întrebare (sau doar cu numărul și răspunsul). Cele marcate cu ⭐ blochează începerea implementării.

## A. Obiective, buget, echipă
1. ⭐ Care este scopul principal al platformei: proiect personal sau de portofoliu, afacere comercială, serviciu public sau ONG?
2. ⭐ Ce buget lunar ai pentru infrastructură (server, bază de date, API-uri de geocodare, LLM)? Ordin de mărime: 0 / < 50 € / 50–300 € / > 300 €.
3. ⭐ Cine va scrie și întreține codul: doar tu cu Claude, o echipă, o firmă externă? Ce limbaje sau tehnologii cunoști?
4. Care e termenul pentru o primă versiune (MVP)?
5. Ce înseamnă succes la 6 luni: număr de anunțuri, număr de vizitatori, venituri?
6. Cum va face platforma bani (dacă e cazul): anunțuri plătite de angajatori, promovări, abonamente, reclame, nimic?
7. Există deja un nume de domeniu (ex. joblatinta.ro)? Identitate vizuală, logo, culori?
8. Platforma va fi operată de o persoană fizică sau de o firmă? Contează pentru termeni, GDPR și contracte cu sursele.

## B. Surse de date (cel mai mare risc)
9. ⭐ Ești de acord ca, la lansare, să **nu** colectăm automat de pe eJobs, BestJobs, LinkedIn, Hipo și OLX până nu verificăm termenii fiecăruia sau obținem acordul lor? Sau ai deja acorduri sau contacte cu vreuna?
10. ⭐ Vrei ca angajatorii să-și poată publica anunțurile **direct** pe JobLaȚintă? Este cea mai sigură sursă juridic, dar presupune conturi de angajator.
11. Ai o listă de angajatori mari (site-uri de cariere) de la care să pornim? Câți?
12. Agenții de recrutare: vrei să le incluzi? Ai parteneri?
13. ANOFM / sectorul public: îl includem de la început, mai târziu sau deloc?
14. Accepți anunțuri de la persoane fizice (gen OLX: „caut menajeră”, „angajez zilier”)? Cresc volumul, dar și riscul de anunțuri false și date personale.
15. Cât text din descriere vrei să afișezi: integral (doar unde e permis), rezumat sau doar titlu, date-cheie și link?
16. Ce faci dacă o sursă îți cere să încetezi colectarea? (Propunere: oprire imediată, automat.)
17. Alte surse pe care le ai în vedere (ex. grupuri Facebook, Indeed, Glassdoor, site-uri de nișă: medical, IT, HoReCa)?

## C. Anunțuri și verificare
18. ⭐ Anunțurile **neverificate** apar pe site cu etichetă sau nu apar deloc până la verificare?
19. ⭐ Cât de mult vrei să moderezi manual? Fiecare anunț nou, doar cele suspecte, sau aproape nimic?
20. Cine e administratorul: doar tu sau mai multe persoane cu roluri diferite (admin, moderator, editor)?
21. Ce consideri „anunț real”? Ajunge să fie activ la sursă, sau vrei verificarea angajatorului (CUI)?
22. Anunțurile publicate prin agenții, cu angajator confidențial, se publică?
23. Anunțurile în limba engleză (frecvente în IT): le includem? Traducem titlul?
24. Anunțurile pentru muncă în străinătate (publicate în România, pentru UE): le includem acum sau doar la extinderea UE?
25. Anunțurile care cer bani candidatului (cursuri, taxe) se resping automat. Ești de acord?
26. Utilizatorii pot raporta anunțuri (fals, expirat, date greșite)? Ce se întâmplă după N raportări?

## D. Categorii
27. ⭐ „Muncă la distanță” și „Muncă necalificată”: le tratăm ca **atribute/filtre** (un job remote rămâne și în domeniul lui) sau ca **categorii separate**?
28. Confirmi lista de subcategorii propusă în `docs/shared/TAXONOMIE.md`? Ce lipsește sau ce e în plus?
29. Adăugăm categoriile candidate: Agricultură, Pază și securitate, Frumusețe, Imobiliare, Sector public, Media, ONG?
30. Un anunț poate avea mai multe categorii (ex. „Contabil cu SAP”: Finanțe + IT)? Câte maximum?
31. Vrei clasificarea și după codurile COR oficiale?

## E. Salarii
32. ⭐ Un anunț cu interval salarial care traversează mai multe benzi (ex. 4.500–7.000 net) apare în toate benzile atinse, doar în banda minimului sau a mediei?
33. ⭐ Vrei să afișăm **estimări** de net din brut (marcate clar)? Sau afișăm doar ce scrie în anunț?
34. Anunțurile cu salariu în care nu scrie nici net, nici brut apar în filtrele pe benzi? (Propunere: nu, doar la „toate”.)
35. Cine validează regulile fiscale (contribuții, impozit, excepții sectoriale) și le actualizează anual? Ai un contabil?
36. Salariile în EUR: le convertim în RON pentru filtre (cu mențiune)?
37. Vrei statistici salariale publice (ex. „mediana pentru Contabil în Cluj”)?
38. Pragurile de plauzibilitate: sub ce valoare lunară și peste ce valoare un salariu e „suspect”?

## F. Geografie
39. Filtrul pe rază: ce valori (5 / 10 / 25 / 50 / 100 km)? Distanța în linie dreaptă e suficientă sau vrei distanță rutieră (mai scumpă)?
40. Pentru București: filtrare pe sector?
41. Accepți un serviciu extern de geocodare (cost sau limite) sau ne limităm la nivel de localitate?
42. Extinderea UE: ce țări primele și când? Interfața va fi și în engleză sau în alte limbi?

## G. Utilizatori și „Găsește jobul potrivit”
43. ⭐ Utilizatorii își fac cont sau totul funcționează anonim? Login cu email, Google, Facebook?
44. Vrei alerte pe email („joburi noi potrivite profilului tău”)? Zilnic sau săptămânal?
45. Utilizatorii pot încărca CV-ul? (Atenție: date personale, deci obligații GDPR mai mari.) În ce scop: doar pentru potrivire, sau pentru a-l trimite cu acordul lor?
46. „Aplică”: doar link spre sursa originală (recomandat) sau aplicare internă pentru anunțurile publicate direct pe JobLaȚintă?
47. Joburi salvate, istoric de căutări, comparator de oferte?
48. Explicațiile recomandărilor: suficient un text scurt cu bife/X sau vrei un scor procentual vizibil?
49. Utilizatorul poate marca anumite criterii ca „obligatorii” și altele ca „preferabile”?
50. Pentru „Experiența profesională”: niveluri (junior/mid/senior) sau ani concreți? Vrei și câmp de competențe (skills)?

## H. Angajatori
51. Paginile de angajator le generăm automat din anunțuri? Angajatorii își pot revendica pagina?
52. Afișăm date oficiale despre firmă (CUI, cifră de afaceri, număr angajați)? Din ce sursă?
53. Recenzii ale angajatorilor? (Recomand să nu, la început: moderare și răspundere juridică.)

## I. Tehnic
54. ⭐ Ai o preferință de tehnologie? Propunerea mea:
    - **Backend și agenți:** Python (FastAPI + worker-i pentru agenți, ex. Celery/RQ sau un orchestrator gen Prefect)
    - **Bază de date:** PostgreSQL + PostGIS + căutare full-text (sau Meilisearch)
    - **Frontend:** Next.js (React), cu randare pe server pentru SEO
    - **Hosting:** un VPS sau un cloud european (date în UE pentru GDPR)
55. ⭐ Agenții vor folosi un **LLM** (ex. Claude) pentru clasificare și extragere, sau doar reguli? LLM-ul e mai precis pe texte libere, dar are cost per anunț. Volumul estimat de anunțuri pe zi?
56. Câte anunțuri active estimezi: 5.000, 50.000, 200.000+? Contează pentru arhitectură și cost.
57. La ce oră să ruleze actualizarea zilnică? Vrei mai multe rulări pe zi pentru anunțurile noi?
58. Unde vrei raportul zilnic: doar în panoul de admin sau și pe email / Telegram / Slack?
59. Ai deja hosting, domeniu sau cont de cloud?
60. Repository-ul `joblatinta` va fi public sau privat?
61. Vrei aplicație mobilă (acum sau mai târziu) sau doar site responsive?

## J. Juridic și GDPR
62. ⭐ Cine răspunde juridic de platformă (operatorul de date)? Ai acces la un jurist pentru Termeni, Politica de confidențialitate și verificarea termenilor surselor?
63. Folosim analytics (ex. Google Analytics, Plausible) și cookie-uri de marketing? Contează pentru bannerul de cookies.
64. Cât timp păstrăm anunțurile expirate? Propunerea din `09-database.md`: arhivare după 90 de zile, ștergere după 24 de luni.
65. Cât timp păstrăm datele unui utilizator inactiv?
66. Accepți anunțuri cu cerințe de vârstă sau sex? (Discriminarea în anunțuri e reglementată. Recomand respingere sau revizuire, cu verificare juridică.)

## K. Panou de administrare
67. Ce statistici vrei să vezi în primul rând? (anunțuri noi/zi, per sursă, per categorie, expirate, erori, vizitatori, căutări populare)
68. Vrei editare în masă (ex. recategorisire a 100 de anunțuri deodată)?
69. Notificări către admin: la ce evenimente (sursă blocată, rulare eșuată, prea multe anunțuri suspecte)?
70. Frecvența actualizărilor: o setare globală sau pe fiecare sursă?

## L. Design și conținut
71. Site-uri de joburi care îți plac ca design sau experiență? Ce nu-ți place la cele existente?
72. Tonul textelor: formal („dumneavoastră”) sau prietenos („tu”)?
73. Cine scrie paginile „Despre noi” și „Contact”? Ce date de contact publicăm?
74. Prioritate mobil: cei mai mulți utilizatori vor căuta de pe telefon. Confirmi abordarea mobile-first?

## M. Despre fișierele .md ale agenților
75. ⭐ Cum vrei să folosești fișierele `.md`: ca **specificație** pentru programatori, ca **prompturi** pentru agenți LLM (ex. Claude Agent SDK) sau ca **subagenți Claude Code** (în `.claude/agents/`)? Le pot adapta pentru fiecare variantă.
76. MANAGER-ul trebuie să fie el însuși un agent AI care decide, sau un orchestrator clasic (cod determinist), cu AI doar în subagenții care interpretează text (EXTRACTOR, CLASSIFIER)? **Recomand varianta a doua**: e mai ieftină, mai previzibilă și mai ușor de depanat.
77. Vrei ca fișierele să rămână în română sau și în engleză (pentru eventuali colaboratori)?

1. Proiect personal și de portofoliu, cu potențial de dezvoltare într-o afacere comercială.
2. Buget inițial 0 €.
3. Dezvoltare individuală, asistată de Claude și GitHub.
9. Da. Nu colectăm automat de pe eJobs, BestJobs, LinkedIn, Hipo și OLX fără verificarea termenilor sau acordul surselor.
10. Da. Angajatorii trebuie să poată publica direct anunțuri pe JobLaȚintă, printr-un sistem de conturi și verificare.
18. Anunțurile neverificate nu apar în lista principală până la verificare.
19. Verificare automată pentru toate anunțurile, cu moderare manuală pentru cele suspecte sau semnalate.
27. Munca la distanță și munca necalificată vor fi atribute și filtre, nu categorii separate.
32. Anunțurile cu interval salarial vor apărea în toate benzile salariale intersectate de acel interval.
33. În prima etapă afișăm doar salariile comunicate explicit în anunț. Estimările net din brut pot fi introduse ulterior, marcate clar și validate fiscal.
43. Căutarea și consultarea anunțurilor vor funcționa fără cont. Conturile vor fi introduse ulterior pentru funcții suplimentare.
54. Accept propunerea tehnică:
55. Abordare hibridă: reguli deterministe pentru operațiunile standard și LLM (Claude) pentru extragerea informațiilor, clasificarea și interpretarea descrierilor.
62. În etapa inițială proiectul este personal.
75. Fișierele .md vor servi atât ca specificații tehnice pentru dezvoltare, cât și ca instrucțiuni și prompturi pentru agenții AI. Structura trebuie să fie compatibilă cu Claude Code și să permită utilizarea subagenților specializați.
76. MANAGER-ul va fi un orchestrator clasic, bazat pe cod determinist, care coordonează agenții specializați. AI va fi utilizat în subagenții care au nevoie să interpreteze texte, precum EXTRACTOR și CLASSIFIER.
77. Fișierele vor fi redactate în limba română, păstrând termenii tehnici în engleză acolo unde sunt consacrați și mai ușor de înțeles.
