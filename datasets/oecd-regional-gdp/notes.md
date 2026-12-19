# oecd_regional_gdp — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_reg_gdp` (sdmx). PIL e valore aggiunto regionale (TL2/TL3) per paese (1980-2025): valori correnti/reali in USD PPP per attività, prezzi e unità.

## Struttura

- Clean: 966741 righe, 16 colonne (`anno`, `ref_area`, `paese`, `livello_territoriale`, `tipo_territorio`, `misura`, `misura_label`, `attivita`, `attivita_label`, `prezzi`, `prezzi_label`, `unita`, `unita_label`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_italia` (7350 righe, 12 colonne), `mart_benchmark` (209076 righe, 11 colonne).

## Grano e chiave

- Clean: chiave `[anno, ref_area, livello_territoriale, tipo_territorio, misura, attivita, prezzi, unita]` unica; `not_null`: `[anno, ref_area]`; `min_rows`: 100.
  - `mart_italia`: chiave `[anno, ref_area, livello_territoriale, tipo_territorio, misura, attivita, prezzi, unita]`, `not_null`: `[anno, ref_area, livello_territoriale, tipo_territorio, misura, attivita, prezzi, unita]`, `min_rows`: 30.
  - `mart_benchmark`: chiave `[anno, ref_area, livello_territoriale, tipo_territorio, misura, attivita, prezzi, unita]`, `not_null`: `[anno, paese, ref_area, livello_territoriale, tipo_territorio, misura, attivita, prezzi, unita]`, `min_rows`: 20.

## Qualità

- Null nel clean: nessuno.

## Cautele

- Copertura mondiale 1980-2025 (3.398 regioni); una riga per regione × anno × livello territoriale × attività × prezzi × misura × unità (USD PPP).
- `mart_italia` e `mart_benchmark` sono le viste ancorate all'Italia e al paniere peer; non sommare attività o prezzi diversi senza filtrarli.
