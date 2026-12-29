# oecd_fua_ghg — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_fua_ghg` (sdmx). Emissioni di gas serra per area funzionale urbana (FUA) nel mondo (1990-2024): CO₂ equivalente per città, inquinante e livello.

## Struttura

- Clean: 1592640 righe, 11 colonne (`anno`, `fua_code`, `citta`, `pollutante`, `pollutante_label`, `unita`, `unita_label`, `livello`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_italia` (2800 righe, 7 colonne), `mart_benchmark` (41580 righe, 7 colonne), `mart_settori` (280 righe, 5 colonne).

## Grano e chiave

- Clean: chiave `[anno, fua_code, pollutante, unita, livello]` unica; `not_null`: `[anno, fua_code]`; `min_rows`: 100.
  - `mart_italia`: chiave `[anno, fua_code, pollutante, unita]`, `not_null`: `[anno, fua_code, citta, pollutante, unita]`, `min_rows`: 50.
  - `mart_benchmark`: chiave `[anno, fua_code, pollutante, unita]`, `not_null`: `[anno, citta, fua_code, pollutante, unita]`, `min_rows`: 30.
  - `mart_settori`: chiave `[anno, pollutante, unita]`, `not_null`: `[anno, pollutante, unita]`, `min_rows`: 10.

## Qualità

- Null nel clean: nessuno.

## Cautele

- Una riga per FUA × anno × inquinante × unità × livello; copertura mondiale (2.528 FUA, 1990-2024), valori in tonnellate di CO₂ equivalente.
- `mart_italia` è ancorato all'Italia; `mart_benchmark` calcola il ranking per FUA/inquinante/unità; `mart_settori` è la media FUA italiana per settore (escluso `GHG_TOTAL`). Le FUA sono aggregazioni funzionali, non confini amministrativi.
