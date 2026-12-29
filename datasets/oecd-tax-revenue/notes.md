# oecd_tax_revenue — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_tax_rev` (sdmx, flow v2.0). Entrate fiscali in % del PIL per paese (1955-2025, settore S13): composizione per categoria di entrata, settore e misura.

## Struttura

- Clean: 1554945 righe, 16 colonne (`anno`, `ref_area`, `paese`, `misura`, `misura_label`, `settore`, `settore_label`, `revenue_category`, `revenue_category_label`, `revenue_specific`, `unita`, `unita_label`, `valuta`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_italia` (61 righe, 8 colonne), `mart_benchmark` (2128 righe, 5 colonne).

## Grano e chiave

- Clean: chiave `[anno, ref_area, misura, settore, revenue_category, revenue_specific, unita, valuta, obs_status, unit_mult]` unica; `not_null`: `[anno, misura]`; `min_rows`: 50.
  - `mart_italia`: chiave `[anno, ref_area, misura, settore, unita]`, `not_null`: `[anno, misura, ref_area, settore, unita]`, `min_rows`: 20.
  - `mart_benchmark`: chiave `[anno, ref_area, misura]`, `not_null`: `[anno, paese, ref_area, misura]`, `min_rows`: 10.

## Qualità

- Null nel clean: nessuno.

## Cautele

- Copertura 1955-2025 su 41 aree OCSE; valori in % del PIL (settore S13), non in miliardi di euro: non sommare tra categorie di entrata senza filtrare. Il totale è `revenue_category='_T'` (v2.0; in v1.0 era `T_SPLIT`).
- Il clean conserva settore (`settore`), categoria (`revenue_category`), voce specifica (`revenue_specific`), valuta (`valuta`) e stato di osservazione; `mart_italia` e `mart_benchmark` filtrano le viste di confronto. Per l'unità usata dai mart (`PT_B1GQ`) `valuta` è sempre `_Z`; le valute nazionali compaiono solo nelle unità monetarie (es. `XDC`/`USD`).
