# oecd_taxing_wages — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_taxing_wages` (sdmx). Cuneo fiscale e salario netto per paese (2000-2025): imposte e contributi sul costo del lavoro per tipo di famiglia, reddito e stato civile.

## Struttura

- Clean: 123968 righe, 18 colonne (`anno`, `ref_area`, `paese`, `misura`, `misura_label`, `tipo_famiglia`, `tipo_famiglia_label`, `reddito_principale`, `reddito_principale_label`, `reddito_secondo`, `reddito_secondo_label`, `stato_civile`, `stato_civile_label`, `unita`, `unita_label`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_italia` (390 righe, 8 colonne), `mart_benchmark` (2730 righe, 7 colonne).

## Grano e chiave

- Clean: chiave `[anno, ref_area, misura, unita, tipo_famiglia, reddito_principale, reddito_secondo, stato_civile]` unica; `not_null`: `[anno, misura]`; `min_rows`: 50.
  - `mart_italia`: chiave `[anno, ref_area, misura, tipo_famiglia, unita]`, `not_null`: `[anno, misura, ref_area, tipo_famiglia, unita]`, `min_rows`: 20.
  - `mart_benchmark`: chiave `[anno, ref_area, misura, unita]`, `not_null`: `[anno, paese, ref_area, misura, unita]`, `min_rows`: 10.

## Qualità

- Null nel clean: `reddito_secondo_label` 61984, `stato_civile_label` 61984.

## Cautele

- Copertura 2000-2025 su 40 aree OCSE; il cuneo fiscale dipende da tipo di famiglia, reddito principale/secondo e stato civile: non confrontare combinazioni diverse senza filtrare.
- Valori in % del costo del lavoro; `mart_italia` e `mart_benchmark` espongono le fette canoniche per famiglia/reddito/stato civile.
