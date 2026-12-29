# oecd_education_attainment — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_edu_attain` (sdmx). Livello di istruzione raggiunto dalla popolazione per regione TL2 e paese (OECD Education at a Glance, 2000-2025): distribuzioni per età, sesso, livello territoriale e misura.

## Struttura

- Clean: 328485 righe, 20 colonne (`anno`, `ref_area`, `paese`, `livello_territoriale`, `tipo_territorio`, `misura`, `misura_label`, `eta`, `eta_label`, `sesso`, `sesso_label`, `educazione`, `educazione_label`, `operazione_statistica`, `operazione_statistica_label`, `unita`, `unita_label`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_italia` (3186 righe, 15 colonne), `mart_benchmark` (18724 righe, 10 colonne), `mart_nazionale` (52 righe, 15 colonne).

## Grano e chiave

- Clean: chiave `[anno, ref_area, livello_territoriale, tipo_territorio, misura, eta, sesso, educazione, unita, operazione_statistica]` unica; `not_null`: `[anno, ref_area]`; `min_rows`: 100.
  - `mart_italia`: chiave `[anno, ref_area, livello_territoriale, tipo_territorio, misura, eta, sesso, educazione, unita]`, `not_null`: `[anno, ref_area, livello_territoriale, tipo_territorio, misura, eta, sesso, educazione, unita]`, `min_rows`: 30.
  - `mart_benchmark`: chiave `[anno, ref_area, livello_territoriale, misura, eta, sesso, educazione, unita]`, `not_null`: `[anno, paese, ref_area, livello_territoriale, misura, eta, sesso, educazione, unita]`, `min_rows`: 20.
  - `mart_nazionale`: chiave `[anno, ref_area, livello_territoriale, tipo_territorio, misura, eta, sesso, educazione, unita]`, `not_null`: `[anno, ref_area, livello_territoriale, tipo_territorio, misura, eta, sesso, educazione, unita]`, `min_rows`: 10.

## Qualità

- Null nel clean: nessuno.

## Cautele

- Copertura regionale TL2 (952 regioni nel mondo, 2000-2025); il clean conserva età, sesso, livello territoriale, tipo territorio e operazione statistica.
- I mart `mart_italia`, `mart_benchmark` e `mart_nazionale` sono ancorati all'Italia (TL2 o CTRY) e al paniere benchmark; il clean completo contiene tutte le aree della fonte. `mart_benchmark` copre `Y25T64` e `Y25T34`.
