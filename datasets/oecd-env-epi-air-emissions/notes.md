# oecd_air_emissions — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_air_emissions` (sdmx). Emissioni di inquinanti atmosferici per paese e area OECD (1990-2024): tonnellate per inquinante, misura e unità, con aggregazioni della fonte.

## Struttura

- Clean: 193058 righe, 10 colonne (`anno`, `ref_area`, `paese`, `inquinante`, `inquinante_label`, `misura`, `unita`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_emissioni_italia` (245 righe, 8 colonne).

## Grano e chiave

- Clean: chiave `[anno, ref_area, inquinante, misura, unita]` unica; `not_null`: `[anno, ref_area, inquinante]`; `min_rows`: 100.
  - `mart_emissioni_italia`: chiave `[anno, ref_area, inquinante, misura, unita]`, `not_null`: `[anno, ref_area, inquinante, misura, unita]`, `min_rows`: 50.

## Qualità

- Null nel clean: nessuno.

## Cautele

- Il filtro `REF_AREA=ITA` è stato rimosso: il clean copre 60 aree nel mondo (1990-2024); `mart_emissioni_italia` è ancorato all'Italia.
- Unità e inquinanti eterogenei (`inquinante`, `misura`, `unita`): non sommare inquinanti o unità diverse; `obs_status` e `unit_mult` sono conservati dal clean.
