---
name: panou-administrare
description: Funcțiile panoului de administrare JobLaȚintă și legătura lor cu agenții.
---

# Panoul de administrare

| Secțiune | Ce face | Agenți implicați |
|---|---|---|
| **Tablou de bord** | Raportul ultimei rulări, anunțuri active, noi azi, expirate, erori, grafice pe 30 de zile | MANAGER |
| **Anunțuri** | Listă cu filtre (stare, sursă, categorie, județ, încredere); vizualizare completă cu proveniența fiecărui câmp | DATABASE |
| **De verificat** | Coada `in_asteptare` + `suspect` + `posibil_duplicat` + raportări de la utilizatori; aprobare sau respingere cu motiv | VALIDATOR, DUPLICATE CHECKER |
| **Corectare** | Editarea oricărui câmp. Salvat cu `provenienta = corectat_admin`, nesuprascris de agenți | DATABASE |
| **Categorii** | Adăugare, redenumire, dezactivare, ordonare; cuvinte cheie; mapare a categoriilor surselor; propuneri de la CLASSIFIER | CLASSIFIER |
| **Surse** | Activare/dezactivare, metodă, stare juridică, limite de rată, prioritate la duplicate, frecvență | COLLECTOR, MONITOR |
| **Angajatori** | Unire/despărțire entități, verificare, editare date publice | COMPANY |
| **Erori agenți** | Jurnalul erorilor, filtrabil pe agent / rulare / cod; reluarea unei sarcini | MANAGER |
| **Istoric** | Pentru orice anunț: cine, ce, când a modificat (agent sau admin) | DATABASE |
| **Statistici** | Pe sursă, categorie, județ, bandă salarială; calitatea datelor; trafic și căutări | SALARY ANALYST, MANAGER |
| **Configurare** | Frecvența și ora rulărilor, praguri (încredere, duplicate, plauzibilitate salarii), benzi salariale, reguli fiscale, retenție, politica de afișare a anunțurilor neverificate | toți |
| **Utilizatori admin** | Roluri (admin / moderator), jurnal de acces | — |

Toate acțiunile adminului se scriu în istoric, cu utilizatorul care le-a făcut.
