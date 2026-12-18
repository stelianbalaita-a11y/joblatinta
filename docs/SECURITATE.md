# Securitate și confidențialitate

| Risc | Măsură implementată | Unde |
|---|---|---|
| Colectare nepermisă | R7: doar surse cu `stare_juridica` „permis…”; refuz automat și jurnalizat; blocajele nu se ocolesc niciodată | `collector.py`, `config/surse.json` |
| XSS din conținut colectat | HTML eliminat/sanitizat la extragere; în site orice valoare trece prin `esc()`; fără `innerHTML` pe date neescapate | `common.curata_html`, `site/js/*` |
| Linkuri periculoase | doar `https://`; `rel="noopener nofollow"`; barieră și în browser | `common.url_https_valid`, `website._publicabil`, `explorare.js` |
| Date personale în anunțuri | contactul se păstrează doar din câmp explicit de contact, nu din text liber; nu se publică niciun contact (test dedicat) | `extractor.py`, `test_fara_date_personale_in_publicare` |
| Anunțuri frauduloase/discriminatorii | reguli de respingere (taxe de înscriere, plăți în avans, discriminare), reguli „suspect” pentru salarii nerealiste/descrieri scurte | `config/validare.json`, `validator.py` |
| Corupere date la oprire bruscă | scriere atomică (fișier temporar + `os.replace`), lock de rulare | `common.save_json`, `manager.py` |
| Pierdere de istoric | istoric append-only; nicio ștergere fizică (retenția doar marchează) | `database.py` |
| Acces la administrare | panoul **nu este în `site/`** (nu se publică). Un site static nu poate avea autentificare reală: administrarea e locală; pentru producție, aplicație cu SSO/MFA | `admin/` |
| CSP | panoul admin are CSP strict; pentru site se recomandă CSP la publicare pe un hosting care permite antete | `admin/index.html` |
| GDPR | profilul rămâne doar în `localStorage`, șters oricând; fără conturi, cookie-uri sau analitice; fără CV-uri; fără aplicare automată; minimizarea datelor | `site/js/comun.js`, `despre.html` |
| Reguli fiscale greșite | marcate „ILUSTRATIV, NEVERIFICAT de un contabil”; estimările poartă ipotezele | `config/reguli_fiscale.json` |
| Secrete | niciun secret în repository; sursele reale ar folosi variabile de mediu / secrete GitHub | – |

**Neacoperit încă** (de făcut înainte de orice utilizare reală): politică de confidențialitate și termeni redactați cu un jurist, autentificare reală pentru admin, limitare de rată pe API (nu există API), scanare de dependențe (proiectul nu are dependențe externe), procedură de ștergere la cererea unei surse.
