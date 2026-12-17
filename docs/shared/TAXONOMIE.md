---
name: taxonomie
description: Categoriile și subcategoriile de locuri de muncă ale JobLaȚintă (propunere inițială, editabilă din panoul de administrare).
---

# Taxonomia categoriilor

Taxonomia este **date, nu cod**. Se stochează în tabelul `categorii` (`id`, `parinte_id`, `nume`, `slug`, `activ`, `ordine`, `cuvinte_cheie[]`, `coduri_cor[]`) și se editează din panoul de administrare. Lista de mai jos este doar valoarea inițială.

Subcategoriile sunt o **propunere** și trebuie confirmate (vezi `INTREBARI.md`).

> **Notă despre COR:** maparea pe Clasificarea Ocupațiilor din România (COR) ar permite o clasificare standardizată. Nu am confirmat ce versiune a COR e în vigoare și unde se poate descărca oficial. Sursa trebuie verificată înainte de implementare.

## Regulă specială: „Muncă la distanță”
„Muncă la distanță” se tratează ca **atribut** (`mod_lucru = remote`), nu ca domeniu. Un programator remote rămâne în „IT și telecomunicații” și apare și în pagina „Remote”. Propunere: categoria e virtuală și se generează din filtru. De confirmat.

## Regulă specială: „Muncă necalificată”
La fel, poate fi atribut (`studii = fara_studii` și `nivel_experienta = fara_experienta`) sau categorie separată. De confirmat.

## Categorii inițiale

| ID | Categorie | Subcategorii propuse |
|---|---|---|
| `admin` | Administrație și secretariat | Secretariat/recepție · Asistent manager · Operator date · Office manager · Arhivare |
| `hr` | Resurse umane și salarizare | Recrutare · Salarizare (payroll) · Administrare personal · Training și dezvoltare · HR business partner |
| `finante` | Contabilitate și finanțe | Contabilitate primară · Contabil șef · Audit · Control financiar · Analist financiar · Bănci · Asigurări · Casierie |
| `it` | IT și telecomunicații | Dezvoltare software · QA/testare · DevOps/cloud · Date și BI · Securitate IT · Suport tehnic/helpdesk · Administrare rețele · ERP/SAP · Telecomunicații · Product/project IT |
| `inginerie` | Inginerie și tehnic | Mecanică · Electrică · Automatizări · Energie · Proiectare · Calitate · Mentenanță · Chimie |
| `productie` | Producție și industrie | Operator producție · Asamblare · Sudură · CNC/strunjire · Ambalare · Șef tură · Industrie alimentară · Textile |
| `logistica` | Logistică și transport | Șofer categoria B · Șofer C/CE (camion) · Curier · Depozit/manipulant · Stivuitorist · Dispecer · Achiziții/supply chain · Expediții |
| `vanzari` | Vânzări și comerț | Agent vânzări · Vânzător/casier retail · Key account · Vânzări B2B · Telesales · Merchandiser · Manager magazin |
| `marketing` | Marketing și publicitate | Marketing digital · Social media · Content/copywriting · PR/comunicare · Design grafic · Brand · SEO/SEM |
| `constructii` | Construcții și instalații | Zidar/fierar · Instalator · Electrician construcții · Inginer constructor · Diriginte șantier · Finisaje · Topograf |
| `horeca` | HoReCa și turism | Bucătar · Ajutor bucătar · Ospătar · Barman · Recepție hotel · Cameristă · Agent turism · Manager restaurant |
| `medical` | Medicină și sănătate | Medic · Asistent medical · Infirmier/îngrijitor · Farmacist · Stomatologie · Laborator · Kinetoterapie · Veterinar |
| `educatie` | Educație și formare | Profesor · Educator/învățător · Formator · Meditații · Personal didactic auxiliar |
| `juridic` | Juridic | Avocat · Consilier juridic · Jurist · Notariat · Executor · Conformitate |
| `management` | Management și coordonare | Top management · Manager departament · Project manager · Team leader · Manager operațional |
| `call_center` | Call center și relații cu clienții | Customer support · Call center inbound · Call center outbound · Suport în limbi străine · Back-office |
| `necalificat` | Muncă necalificată | Muncitor necalificat · Curățenie · Pază și protecție · Ajutor depozit · Grădinărit/întreținere |
| `remote` | Muncă la distanță *(virtuală, vezi mai sus)* | — |

## Categorii candidate (nu apar în specificație)
Agricultură · Pază și securitate (separat de necalificat?) · Frumusețe și wellness · Imobiliare · Sector public/administrație publică · Media și jurnalism · Artă și design · ONG. De decis (vezi `INTREBARI.md`).

## Reguli pentru adăugarea categoriilor
- Doar administratorul adaugă, redenumește sau dezactivează categorii.
- O categorie dezactivată nu se șterge. Anunțurile vechi o păstrează, iar CLASSIFIER nu o mai folosește.
- Slug-ul rămâne stabil după publicare. La redenumire se creează un redirect 301.
