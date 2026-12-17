---
name: protocol-agenti
description: Formatul mesajelor dintre agenți, tratarea erorilor, idempotența și jurnalizarea în JobLaȚintă.
---

# Protocolul de comunicare între agenți

## 1. Plicul mesajului

Orice sarcină trimisă de MANAGER către un subagent și orice răspuns au forma:

```json
{
  "rulare_id": "2026-12-17T03:00:00Z#zilnica",
  "sarcina_id": "uuid",
  "agent": "CLASSIFIER",
  "versiune_agent": "1.0.0",
  "tip": "cerere | raspuns | eroare",
  "incercare": 1,
  "payload": { },
  "creat_la": "timestamp"
}
```

Un răspuns conține și:

```json
{
  "status": "ok | partial | eroare",
  "rezultate": [ ],
  "avertismente": [ { "cod": "...", "mesaj": "...", "anunt_id": "..." } ],
  "erori": [ { "cod": "...", "mesaj": "...", "recuperabil": true } ],
  "metrici": { "procesate": 0, "durata_ms": 0 }
}
```

## 2. Coduri de eroare comune

| Cod | Semnificație | Recuperabil |
|---|---|---|
| `SOURCE_UNREACHABLE` | Sursa nu răspunde (timeout, DNS, 5xx) | da (retry cu backoff) |
| `SOURCE_RATE_LIMITED` | 429 / limită atinsă | da (după pauză) |
| `SOURCE_BLOCKED` | 403, captcha, blocare | **nu**: sursa se oprește și se alertează adminul |
| `SOURCE_FORMAT_CHANGED` | Structura paginii sau a feedului s-a schimbat | nu: alertă admin |
| `PARSE_FAILED` | Anunțul nu poate fi interpretat | nu: anunțul merge în coada de revizuire |
| `LOW_CONFIDENCE` | Scor de încredere sub prag | nu: revizuire manuală |
| `POLICY_CONFLICT` | O regulă obligatorie ar fi încălcată | nu: blocare și alertă |
| `DB_CONFLICT` | Conflict de scriere sau de versiune | da |
| `EXTERNAL_API_ERROR` | Geocodare, registru firme etc. | da |

## 3. Retry și backoff
- Maximum 3 încercări pentru erorile recuperabile, cu backoff exponențial (ex. 30 s, 2 min, 10 min) și jitter.
- Erorile nerecuperabile nu se reîncearcă în aceeași rulare.
- Un subagent căzut nu oprește rularea. MANAGER marchează pasul `partial` și continuă cu ce se poate.

## 4. Idempotență
- Orice operație de scriere poartă `sarcina_id`. Reluarea aceleiași sarcini nu produce înregistrări duplicate.
- Inserarea anunțurilor folosește upsert pe cheia `(sursa_id, id_extern)` sau, în lipsa ID-ului extern, pe `(sursa_id, url_canonic)`.

## 5. Jurnalizare
- Fiecare agent scrie în `jurnal_agenti`: `{rulare_id, sarcina_id, agent, nivel, cod, mesaj, anunt_id?, timestamp}`.
- Fără date personale în clar în jurnale (R10).
- Erorile apar în panoul de administrare, în secțiunea „Erori agenți”.

## 6. Versionare
- Fiecare agent are `versiune_agent` (semver). Rezultatele salvate rețin versiunea care le-a produs, ca reprocesarea să fie posibilă după o îmbunătățire.
