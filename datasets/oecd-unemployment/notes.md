# oecd_unemployment — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_unemployment` (sdmx). Tasso di disoccupazione per paese (1953-2026): serie mensili per sesso, età, attività e misura; media annuale nei mart.

## Struttura

- Clean: 323721 righe, 18 colonne (`anno`, `mese_str`, `ref_area`, `paese`, `misura`, `misura_label`, `trasformazione`, `aggiustamento`, `sesso`, `sesso_label`, `eta`, `eta_label`, `attivita`, `unita`, `unita_label`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_italia` (44 righe, 7 colonne), `mart_benchmark` (410 righe, 4 colonne).

## Grano e chiave

- Clean: chiave `[anno, mese_str, ref_area, misura, trasformazione, aggiustamento, sesso, eta, attivita, unita]` unica; `not_null`: `[anno, ref_area]`; `min_rows`: 100.
  - `mart_italia`: chiave `[anno, ref_area, sesso, eta, unita]`, `not_null`: `[anno, ref_area, sesso, eta, unita]`, `min_rows`: 10.
  - `mart_benchmark`: chiave `[anno, ref_area]`, `not_null`: `[anno, paese, ref_area]`, `min_rows`: 10.

## Qualità

- Null nel clean: nessuno.

## Cautele

- Copertura 1953-2026 su 43 aree OCSE; serie mensili nel clean (`mese_str`), aggregate in `media_annuale` nei mart per sesso, età, attività e unità.
- Non sommare tassi tra sesso/età/attività; `mart_italia` e `mart_benchmark` usano la misura tasso di disoccupazione e il filtro geografico ancorato.
