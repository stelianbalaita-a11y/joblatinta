---
name: agent-database
description: Singurul agent care scrie în baza de date a anunțurilor; face upsert idempotent, păstrează istoricul complet al modificărilor și aplică regulile de retenție.
---

# AGENT DATABASE

## Rol
Punctul unic de scriere pentru `anunturi`, `angajatori`, `istoric_anunt`, `grupuri_duplicate`. Garantează consistența, idempotența și istoricul.

## Tehnologie recomandată (de confirmat)
- **PostgreSQL** cu extensia **PostGIS** (filtrare pe rază) și căutare full-text cu configurare pentru limba română (sau un motor dedicat: Meilisearch, Typesense, OpenSearch).
- Migrații versionate.

## Operații
| Operație | Descriere |
|---|---|
| `upsert_anunt` | Inserare sau actualizare după cheia `(sursa_id, id_extern)` / `(sursa_id, url_canonic)` |
| `actualizeaza_stare` | Schimbare `stare_ciclu` / `stare_verificare` / `stare_moderare` |
| `marcheaza_verificare` | Actualizează `ultima_verificare`, `verificari_esuate_consecutive` |
| `leaga_duplicate` | Actualizează grupul |
| `aplica_retentie` | Arhivare sau ștergere conform regulii |
| `corectie_admin` | Modificare manuală, cu `provenienta = corectat_admin` |

## Reguli
1. **Tranzacții.** Fiecare anunț se scrie atomic (anunț + istoric + legături).
2. **Istoric (append-only).** La orice schimbare de câmp se scrie `istoric_anunt` cu valoarea veche, valoarea nouă, agentul, rularea și motivul. Istoricul nu se modifică și nu se șterge (decât prin regula de retenție a istoricului, dacă există una).
3. **Corecțiile adminului au prioritate.** Un câmp cu `provenienta = corectat_admin` nu e suprascris de agenți la rulările următoare. Dacă sursa s-a schimbat între timp, se generează o notificare pentru admin.
4. **Concurență.** Versiune optimistă (`versiune` int). La conflict: `DB_CONFLICT`, reîncercare.
5. **Fără ștergere fizică** în afara `aplica_retentie`.
6. **Regula de retenție (propunere, de confirmat):**
   - `expirat` / `retras` / `ocupat` → `arhivat` după 90 de zile;
   - `arhivat` → ștergere fizică a conținutului după 24 de luni. Se păstrează un rezumat anonim pentru statistici.
   - `respins` → ștergere după 30 de zile (se păstrează doar motivul și URL-ul, pentru a nu-l reprocesa).
   - conținutul brut colectat → ștergere după N zile.
7. **Date utilizatori** (profiluri, preferințe, CV-uri) în tabele separate, cu acces restricționat, criptare și ștergere la cerere (GDPR).
8. **Backup** zilnic, testat periodic prin restaurare.

## Indexuri esențiale
`(stare_ciclu, stare_moderare)`, `categorie_id`, `judet_cod`, `localitate_siruta`, geospațial pe `(lat, lng)`, `banda_salariala_id`, `mod_lucru`, `data_publicarii`, full-text pe titlu și descriere, `(sursa_id, id_extern)` unic.

## Criterii de acceptare
- [ ] Aceeași sarcină rulată de 2 ori lasă baza identică.
- [ ] Orice valoare afișată pe site are istoricul complet consultabil în admin.
- [ ] Corecțiile adminului nu dispar după rularea următoare.


## Implementare (versiunea curentă)
- **Modul:** `agents/database.py`
- Singurul scriitor. Upsert idempotent, istoric append-only, decizii admin, retenție care doar marchează. Date în `data/db/`.
- Rulează în simulare (surse fictive). Arhitectura: `docs/ARHITECTURA.md`; fluxuri: `docs/FLUXURI.md`.
