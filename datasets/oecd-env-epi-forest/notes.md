# oecd_forest — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_forest` (sdmx). Risorse forestali per paese (1950-2024): superficie, volume di legname e indicatori correlati per paese e unità.

## Struttura

- Clean: 4285 righe, 9 colonne (`anno`, `ref_area`, `paese`, `indicatore`, `indicatore_label`, `unita`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_forest_italia` (49 righe, 7 colonne).

## Grano e chiave

- Clean: chiave `[anno, ref_area, indicatore, unita]` unica; `not_null`: `[anno, ref_area, indicatore]`; `min_rows`: 40.
  - `mart_forest_italia`: chiave `[anno, ref_area, indicatore, unita]`, `not_null`: `[anno, ref_area, indicatore, unita]`, `min_rows`: 20.

## Qualità

- Null nel clean: nessuno.

## Cautele

- Copertura mondiale 1950-2024 (41 aree); indicatori e unità diversi (`indicatore`, `unita`) non vanno sommati tra loro.
- Il filtro Italia è stato rimosso dal clean; `mart_forest_italia` è la vista ancorata all'Italia.
