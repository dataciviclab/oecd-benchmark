# oecd_share_prices — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_share_prices` (sdmx). Indici dei prezzi azionari (base 2015=100, mensile) per Italia e paesi benchmark — OECD Financial Market, 1955-2026 (Italia dal 1957)

## Struttura

- Clean: 4669 righe, 11 colonne (`anno`, `mese`, `periodo`, `ref_area`, `paese`, `misura`, `unita`, `base_periodo`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_italia` (838 righe, 5 colonne), `mart_benchmark` (391 righe, 5 colonne).

## Grano e chiave

- Clean: chiave `[anno, mese, ref_area, misura, unita, base_periodo]` unica; `not_null`: `[anno, ref_area, valore]`; `min_rows`: 1000.
  - `mart_italia`: chiave `[anno, mese]`, `not_null`: `[anno, mese, valore]`, `min_rows`: 700.
  - `mart_benchmark`: chiave `[anno, ref_area]`, `not_null`: `[anno, ref_area, paese, media_annua]`, `min_rows`: 100.

## Qualità

- Null nel clean: nessuno.
- Null in `mart_italia`: `variazione_annua_pct` 12.

## Cautele

- Indici dei prezzi azionari mensili (base 2015=100) per Italia e 5 paesi benchmark; copertura 1955-2026 (Italia dal 1957).
- `mart_italia` espone la serie mensile e la variazione annua (`variazione_annua_pct`); `mart_benchmark` usa la media annua per paese e i mesi osservati.
