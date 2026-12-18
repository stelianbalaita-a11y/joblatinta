---
name: surse
description: Registrul surselor de colectare ale JobLaȚintă, cu statutul juridic și tehnic de verificat pentru fiecare.
---

# Registrul surselor

> **Important.** Statutul juridic și tehnic de mai jos **nu este verificat**. Nu am confirmat termenii actuali de utilizare și nici existența unor API-uri publice pentru aceste platforme. Termenii se pot schimba oricând. Înainte de activarea unei surse, cineva trebuie să citească termenii actuali și, ideal, să obțină acordul scris al platformei. Toate sursele pornesc cu `activ = false`.

## Câmpuri în tabelul `surse`

`id`, `nume`, `tip` (agregator / board / angajator / agentie / public), `metoda` (`api`, `feed_xml`, `feed_json`, `parteneriat`, `scraping_permis`, `manual`), `url_baza`, `activ`, `stare_juridica` (`neverificat`, `permis`, `permis_cu_conditii`, `interzis`), `conditii_utilizare` (text: ce putem afișa, cât text, atribuire), `limita_rata` (cereri/minut), `respecta_robots` (bool), `frecventa`, `prioritate_dedup` (sursa preferată la duplicate), `contact_partener`, `data_ultimei_revizuiri_juridice`.

## Sursele din specificație: ce trebuie verificat

| Sursă | Observații (neconfirmate) | De verificat |
|---|---|---|
| **eJobs** | Nu am informații sigure despre un API public. | Termeni de utilizare; posibil parteneriat sau feed pentru agregatori |
| **BestJobs** | Idem. | Idem |
| **LinkedIn Jobs** | Cred că termenii LinkedIn interzic scraping-ul automat și că accesul la datele de joburi e restrâns la parteneri aprobați. Nu pot confirma condițiile actuale. | Recomand să **nu** se colecteze automat fără acord explicit |
| **Hipo** | Nu am informații sigure. | Termeni; parteneriat |
| **OLX Locuri de muncă** | Nu am informații sigure despre un API pentru anunțuri de joburi. Anunțurile OLX pot fi publicate de persoane fizice, deci risc mai mare de date personale (R4). | Termeni; filtrare suplimentară a datelor personale |
| **ANOFM** | Instituție publică; publică locuri de muncă vacante. Nu am verificat dacă există un set de date deschis (ex. pe data.gov.ro) sau ce licență are. | Existența unui set de date deschis și licența; activare doar dacă se dorește sectorul public |
| **Site-uri de cariere ale angajatorilor** | Multe folosesc platforme ATS (ex. Workday, SmartRecruiters, Greenhouse, Lever, Teamtailor), unele cu feeduri sau API-uri publice de joburi. | Lista de angajatori țintă; termenii fiecărui ATS |
| **Agenții de recrutare** | Pot oferi feed direct (XML/JSON) prin parteneriat. | Parteneriate |
| **Publicare directă** | Angajatorii își publică singuri anunțurile pe JobLaȚintă. Este cea mai sigură sursă juridic. | Decizie de produs (vezi `INTREBARI.md`) |

## Surse alese pentru început (2026-12-18)

| Sursă | Tip | Stare | De verificat înainte de activare |
|---|---|---|---|
| Orange România | angajator | `activ=false`, `stare_juridica=neverificat` | Anunțurile par să fie pe `jobs.orange.ro` (link găsit pe `www.orange.ro/jobs/`). Nu am citit încă acel site: `robots.txt`, termeni, marcaj `JobPosting`. `www.orange.ro/robots.txt` nu blochează `/jobs/`. `careers.orange.com` (grup) a dat eroare 502 |
| Vodafone (`jobs.vodafone.com`) | angajator | `activ=false`, `stare_juridica=neverificat` | **Tehnic promițător.** Verificat pe 2026-12-18: `robots.txt` permite `/careers`; există `sitemap.xml` cu ~1.100 de URL-uri (toată lumea, ~55 cu „romania” în adresă); o pagină de job din România conține marcaj `schema.org/JobPosting` (titlu, dată, descriere, tip angajare, locație, `validThrough`), limba descrierii poate fi engleza. **Termenii de utilizare nu au fost citiți** și nu am verificat dacă ei permit reutilizarea. |

### Citirea termenilor (2026-12-18)
- **Orange, `www.orange.ro/termeni-si-conditii/`:** pagina de termeni a site-ului principal spune că accesul e „limitat, în interes personal” și că utilizatorul nu are dreptul să copieze, să reproducă sau să exploateze site-ul „în scopuri comerciale” fără acordul prealabil scris al Orange. Nu am confirmat dacă se aplică și la `jobs.orange.ro`, care are probabil termeni separați. **Concluzie provizorie: fără acord scris, nu colectăm de la Orange.**
- **Orange, `jobs.orange.ro`:** nu a putut fi citit (conexiune resetată de două ori). Nu știm dacă blocarea e a serverului sau a rețelei sesiunii.
- **Vodafone, `jobs.vodafone.com`:** adresele `/careers/terms` și `/careers/privacy` nu afișează termeni, ci pagina de căutare joburi. Pe `www.vodafone.ro` nu am găsit pagina de termeni (adresele încercate dau 404). **Termenii nu au fost găsiți.**

Constatările de mai sus sunt tehnice. Nicio sursă nu se activează până nu sunt citiți și acceptați termenii de utilizare.

## Cei 5 angajatori privați mari (verificare tehnică, 2026-12-18)

Alegere: Kaufland, Lidl, Banca Transilvania, OMV Petrom, Carrefour (după clasamente din presă; cifrele de salariați sunt orientative). Toate rămân `activ=false` până la decizia adminului.

| Sursă | Constatări | Concluzie provizorie |
|---|---|---|
| Kaufland, `cariere.kaufland.ro` | `robots.txt` interzice doar `/cps/`. Există `sitemap-jobs.xml`. O pagină de job conține `JobPosting`. Am găsit doar politica de confidențialitate; **termeni de utilizare nu am găsit** | Tehnic potrivit. Termenii lipsesc, deci neconfirmat juridic |
| Lidl, `cariere.lidl.ro` | La fel ca Kaufland (aceeași structură de site). Nu am găsit nicio pagină de termeni sau de confidențialitate la adresele încercate | Tehnic potrivit. Termeni negăsiți |
| Banca Transilvania | `www.bancatransilvania.ro` a răspuns „Acces blocat / Access denied” pentru acest acces automat | **Nu colectăm.** Blocarea nu se ocolește. Eventual acord scris |
| OMV Petrom | `robots.txt` nu interzice nimic. Pagina de joburi trimite la `careers.omv.com/Petrom/`, un alt site, neverificat. Pagina `omvpetrom.com` nu are `JobPosting` | De verificat `careers.omv.com` (host separat) |
| Carrefour, `carrefour.ro/corporate/cariere` | `robots.txt` interzice doar zone de client și căutare. Pagina de cariere nu conține `JobPosting` în HTML; anunțurile se încarcă probabil dinamic | Neclar. De citit termenii și de văzut de unde vin anunțurile |

Observație: „permis de robots.txt” și „date structurate publice” nu înseamnă acord de reutilizare. Termenii și dreptul asupra bazelor de date rămân de verificat de un jurist înainte de activare.

## Formate de feed utile
- Feed XML/JSON de joburi, cel mai simplu pentru parteneriate.
- Marcaj `schema.org/JobPosting` pe paginile angajatorilor. Extragerea lui e mult mai robustă decât parsarea HTML-ului.

## Reguli de colectare
1. Fără autentificare cu conturi false și fără ocolirea captcha sau a blocărilor.
2. User-Agent identificabil, cu pagină de contact pentru administratorii site-urilor.
3. Se respectă limita de rată și `robots.txt`.
4. La `SOURCE_BLOCKED` sau la o cerere de încetare, sursa se dezactivează imediat și se anunță adminul.
5. Cât text din descriere se afișează depinde de `conditii_utilizare`. Implicit: rezumat și link spre original.
