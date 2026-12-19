# oecd_green_transition — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_green_transition` (sdmx). Indicatori della transizione verde per paese (1990-2024): emissioni, energia, innovazione e ambiente per area OECD e misura.

## Struttura

- Clean: 46264 righe, 9 colonne (`anno`, `ref_area`, `paese`, `indicatore`, `indicatore_label`, `unita`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_green_transition_italia` (67 righe, 7 colonne).

## Grano e chiave

- Clean: chiave `[anno, ref_area, indicatore, unita]` unica; `not_null`: `[anno, ref_area, indicatore]`; `min_rows`: 50.
  - `mart_green_transition_italia`: chiave `[anno, ref_area, indicatore, unita]`, `not_null`: `[anno, ref_area, indicatore, unita]`, `min_rows`: 20.

## Qualità

- Null nel clean: nessuno.

## Cautele

- Copertura mondiale 1990-2024 (92 aree); indicatori e unità eterogenei, non sommabili tra loro.
- Il filtro Italia è stato rimosso dal clean; `mart_green_transition_italia` è la vista ancorata all'Italia.
