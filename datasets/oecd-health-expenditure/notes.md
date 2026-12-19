# oecd_health_expenditure — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Fonte/raw: `sdmx_sha` (sdmx). Spesa sanitaria per paese (1970-2025, 8 economie OCSE): quota di PIL e USD PPP per funzione, regime di finanziamento, erogatore e misura.

## Struttura

- Clean: 2466028 righe, 26 colonne (`anno`, `ref_area`, `paese`, `misura`, `misura_label`, `unita`, `unita_label`, `financing_scheme`, `financing_scheme_label`, `financing_scheme_rev`, `financing_scheme_rev_label`, `function_code`, `function_label`, `mode_provision`, `mode_provision_label`, `provider`, `provider_label`, `factor_provision`, `factor_provision_label`, `asset_type`, `asset_type_label`, `price_base`, `price_base_label`, `unit_mult`, `obs_status`, `valore`).
- Mart: `mart_italia` (2723 righe, 12 colonne), `mart_benchmark` (2974 righe, 7 colonne).

## Grano e chiave

- Clean: chiave `[anno, ref_area, misura, unita, financing_scheme, financing_scheme_rev, function_code, mode_provision, provider, factor_provision, asset_type, price_base]` unica; `not_null`: `[anno, misura]`; `min_rows`: 50.
  - `mart_italia`: chiave `[anno, ref_area, misura, unita, financing_scheme, function_code, provider]`, `not_null`: `[anno, misura, ref_area, unita, financing_scheme, function_code, provider]`, `min_rows`: 30.
  - `mart_benchmark`: chiave `[anno, ref_area, misura, unita]`, `not_null`: `[anno, paese, ref_area, misura, unita]`, `min_rows`: 20.

## Qualità

- Null nel clean: `obs_status` 2318231.

## Cautele

- Copertura 1970-2025 su 8 economie OCSE (G7 + Spagna); unità e misure diverse (quota di PIL, USD PPP, ...), non sommare unità diverse.
- Il clean conserva il dettaglio per `financing_scheme` (e revisione), `function_code`, `mode_provision`, `provider`, `factor_provision`, `asset_type`, `price_base`; `mart_italia` e `mart_benchmark` sono le viste aggregate.
