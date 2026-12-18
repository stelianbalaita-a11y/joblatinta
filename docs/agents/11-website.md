---
name: agent-website
description: Publică pe site datele verificate (index de căutare, cache, sitemap, date structurate SEO) și asigură etichetarea corectă a anunțurilor neverificate, estimate sau expirate.
---

# AGENT WEBSITE

## Rol
Puntea dintre baza de date și site. După fiecare rulare, aduce site-ul la zi: indexul de căutare, paginile generate, sitemap-ul, cache-ul. Se asigură că **ce se afișează respectă regulile de etichetare**.

## Ce publică
Doar anunțurile cu:
- `stare_verificare ≠ respins`;
- `stare_moderare ∈ {auto_aprobat, aprobat}` (sau `in_asteptare`, cu etichetă, dacă adminul permite);
- `url_original` valid.

## Operații
1. Actualizează indexul de căutare (inserare / modificare / eliminare pentru anunțurile expirate).
2. Invalidează cache-ul paginilor afectate (anunț, categorie, județ, localitate, angajator, home).
3. Regenerează `sitemap.xml` (anunțuri active plus pagini de listare).
4. Generează pe pagina anunțului marcajul `schema.org/JobPosting`, **doar** cu câmpurile reale. Salariul apare în marcaj doar dacă e declarat, nu estimat.
5. Pentru anunțurile expirate: pagina rămâne, cu banner „Anunț expirat la data X” și anunțuri similare. Marcajul JobPosting se elimină.
6. Actualizează contoarele (anunțuri per categorie, județ, bandă) pentru meniuri și filtre.

## Etichete obligatorii pe site
| Situație | Etichetă |
|---|---|
| `stare_verificare = neverificat` | „Neverificat” |
| `stare_verificare = suspect` (dacă e vizibil) | „În verificare” |
| `stare_ciclu = posibil_indisponibil` | „Disponibilitate în reverificare” |
| Salariu estimat | „Estimat”, cu tooltip care arată ipotezele |
| `tip_salariu = necunoscut` | „Net/brut nespecificat” |
| Câmp `null` | „Nespecificat în anunț” (sau câmpul nu se afișează) |
| Mereu | „Sursa: X” + link „Vezi anunțul original” + „Ultima verificare: data” |

## Paginile site-ului (servite din datele publicate)
Pagina principală · Toate locurile de muncă · Categorii și domenii · După județ · După localitate · După salariu · Remote · Pagina anunțului · Angajatori (listă + pagina fiecăruia) · Găsește jobul potrivit (recomandări) · Despre noi · Contact · Politica de confidențialitate · Termeni și condiții · *(propus:)* Politica de cookies · Cum verificăm anunțurile · Raportează un anunț.

## Reguli
- Textul descrierii afișat respectă `conditii_utilizare` ale sursei (integral, rezumat sau doar link).
- URL-uri prietenoase și stabile: `/joburi/{categorie}/{judet}/{slug}-{id-scurt}`.
- Paginile de listare fără rezultate se marchează `noindex` (evită paginile goale în SEO).
- Fiecare pagină de anunț are buton „Raportează” (anunț fals, expirat, date greșite). Raportările ajung în panoul de administrare.

## Criterii de acceptare
- [ ] Un anunț marcat expirat dispare din căutare în cel mult 1 h de la sfârșitul rulării.
- [ ] Nicio pagină de anunț nu e fără link spre sursa originală.
- [ ] Marcajul JobPosting nu conține salarii estimate.


## Implementare (versiunea curentă)
- **Modul:** `agents/website.py, site/, admin/`
- Exportă doar anunțuri publicabile; pagini: Explorează, Recomandări, Profil, Despre; deep-link `index.html#<id>`; panoul admin local în `admin/`.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
