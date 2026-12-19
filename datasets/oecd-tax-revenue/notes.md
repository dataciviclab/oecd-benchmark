# oecd_tax_revenue — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_tax_rev` (sdmx). Entrate fiscali in % del PIL per paese (1965-2022, settore S13): composizione per categoria di entrata, settore e misura.

## Struttura

- Clean: 1496211 righe, 15 colonne (`anno`, `ref_area`, `paese`, `misura`, `misura_label`, `settore`, `settore_label`, `revenue_category`, `revenue_category_label`, `revenue_specific`, `unita`, `unita_label`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_italia` (58 righe, 8 colonne), `mart_benchmark` (1048 righe, 5 colonne).

## Grano e chiave

- Clean: chiave `[anno, ref_area, misura, settore, revenue_category, revenue_specific, unita, obs_status, unit_mult]` unica; `not_null`: `[anno, misura]`; `min_rows`: 50.
  - `mart_italia`: chiave `[anno, ref_area, misura, settore, unita]`, `not_null`: `[anno, misura, ref_area, settore, unita]`, `min_rows`: 20.
  - `mart_benchmark`: chiave `[anno, ref_area, misura]`, `not_null`: `[anno, paese, ref_area, misura]`, `min_rows`: 10.

## Qualità

- Null nel clean: nessuno.

## Cautele

- Copertura 1965-2022 su 39 aree OCSE; valori in % del PIL (settore S13), non in miliardi di euro: non sommare tra categorie di entrata senza filtrare.
- Il clean conserva settore (`settore`), categoria (`revenue_category`), voce specifica (`revenue_specific`) e stato di osservazione; `mart_italia` e `mart_benchmark` filtrano le viste di confronto.
