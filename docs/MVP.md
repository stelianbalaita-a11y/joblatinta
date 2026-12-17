# MVP: versiunea minimă a site-ului

Site static (HTML, CSS, JavaScript simplu), fără server și fără build. Se deschide direct `site/index.html` sau se publică pe orice hosting static.

## Pagini
| Pagină | Fișier | Ce face |
|---|---|---|
| Explorează | `site/index.html` | Căutare, filtre (domeniu, județ, mod de lucru, salariu, internațional), listă de anunțuri și detaliu alături |
| Profilul meu | `site/profil.html` | Profil în 3 pași (onboarding), salvat doar în browser |
| Despre | `site/despre.html` | Despre, cum verificăm, confidențialitate pe scurt, contact |

## Cele 10 cerințe: ce e făcut acum și ce urmează

| # | Cerință | În MVP | Mai târziu |
|---|---|---|---|
| 1 | Acces rapid la oportunități | ✅ Căutare + filtre pe o singură pagină, detaliu fără reîncărcare | Pagini SEO pe categorie, județ, localitate |
| 2 | Aplicare simplificată | ✅ Un singur buton spre sursa originală; joburi salvate | Aplicare directă pentru anunțurile publicate pe JobLaȚintă (cu acordul explicit al candidatului) |
| 3 | Interfață ușor de utilizat | ✅ Responsive, mobile-first, accesibilă din tastatură | Testare cu utilizatori reali |
| 4 | Evaluarea competențelor prin AI | ⚠️ Doar potrivire **explicabilă, fără AI**, între competențele declarate și cele cerute | Evaluare AI: necesită server, model AI, consimțământ și reguli GDPR (vezi întrebările de mai jos) |
| 5 | Interviuri automatizate | ❌ | Necesită server, înregistrare audio/video, consimțământ, stocare securizată |
| 6 | Proiecte internaționale | ✅ Filtru „Proiecte internaționale” | Extindere UE, interfață în engleză |
| 7 | Potrivirea talentelor cu proiectele | ✅ Scor 0–100 + explicații ✔/✘/? pentru fiecare anunț | Agentul RECOMMENDER pe server, alerte pe email |
| 8 | Reducerea timpului de recrutare | ✅ Indirect: filtre + potrivire | Panou pentru angajatori |
| 9 | Colaborare remote | ✅ Filtru remote/hibrid/sediu; preferință în profil | — |
| 10 | Onboarding digitalizat | ✅ Onboarding-ul **candidatului** pe platformă (profil în 3 pași) | Onboarding la angajator după angajare: contracte, documente |

## Date
- `site/js/date-demo.js` conține **6 anunțuri fictive**, marcate `demo: true`, cu angajatori „Firmă demonstrativă X” și linkuri example.com. Cât timp există, site-ul afișează un banner galben „Versiune de test”.
- Când agenții produc date reale, fișierul se înlocuiește cu un export JSON (aceleași câmpuri, subset din `docs/shared/SCHEMA-ANUNT.md`). Bannerul dispare automat.

## Reguli respectate
- Salariul e afișat exact ca în anunț (net / brut / nespecificat). Nu se face conversie.
- Câmpurile lipsă apar ca „Nespecificat în anunț”.
- Anunțurile neverificate au eticheta „Neverificat”.
- Nu se trimit date ale utilizatorului nicăieri. Profilul stă în `localStorage`.
- Fiecare anunț are link spre sursă, data publicării și data ultimei verificări.

## Rulare locală
```bash
cd site && python3 -m http.server 8000
```
apoi deschide http://localhost:8000.
