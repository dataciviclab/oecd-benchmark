# oecd_fua_economy — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_fua_economy` (sdmx). PIL e valore aggiunto per area funzionale urbana (FUA) in Europa (2000-2023): indicatori economici per città, misura e livello.

## Struttura

- Clean: 57331 righe, 11 colonne (`anno`, `fua_code`, `citta`, `misura`, `misura_label`, `unita`, `unita_label`, `livello`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_italia` (2250 righe, 7 colonne), `mart_benchmark` (660 righe, 7 colonne).

## Grano e chiave

- Clean: chiave `[anno, fua_code, misura, unita, livello]` unica; `not_null`: `[anno, fua_code]`; `min_rows`: 50.
  - `mart_italia`: chiave `[anno, fua_code, misura, unita]`, `not_null`: `[anno, fua_code, citta, misura, unita]`, `min_rows`: 30.
  - `mart_benchmark`: chiave `[anno, fua_code, misura, unita]`, `not_null`: `[anno, citta, fua_code, misura, unita]`, `min_rows`: 20.

## Qualità

- Null nel clean: nessuno.

## Cautele

- Una riga per area funzionale urbana (FUA) × anno × misura × unità × livello; copertura Europa (553 FUA, 2000-2023), valori in USD PPP.
- `mart_italia` è ancorato all'Italia; `mart_benchmark` calcola il ranking per FUA/misura/unità. Le FUA sono aggregazioni funzionali, non confini amministrativi.
