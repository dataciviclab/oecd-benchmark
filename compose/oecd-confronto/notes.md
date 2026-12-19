# oecd_confronto — note

## Fonte

- OECD Data Explorer — API SDMX pubblica (`https://data-explorer.oecd.org/`), nessuna chiave richiesta. Compose mart-only; support: `entrate_fiscali`, `cuneo_fiscale`, `disoccupazione`, `spesa_sanitaria`, `prezzi_azionari`, `emissioni`, `foreste`, `transizione`, `regioni_gdp`, `istruzione`, `fua_gdp`, `fua_ghg`, `geo`, `geo_regioni`, `geo_citta`. Superficie di confronto internazionale OECD su tre grain (paese, regione, città) con schema unico: un indicatore per riga, tutte le geografie della fonte, aggregati dichiarati dalla fonte come righe esplicite. Chiave: (anno, ref_area, indicatore, dettaglio, misura, unita). Contratto in docs/BENCHMARK_CONTRACT.md. Le fette canoniche (quale misura, quale unita) sono quelle gia' deliberate in ciascun `mart_benchmark`, ma senza il filtro peer cablato: il peer set e' un filtro di lettura (support/peer_set.csv).

## Struttura

- Mart: `mart_confronto_paese` (122131 righe, 18 colonne), `mart_confronto_regione` (218458 righe, 18 colonne), `mart_confronto_citta` (77067 righe, 18 colonne).

## Grano e chiave

  - `mart_confronto_paese`: chiave `[anno, ref_area, indicatore, dettaglio, misura, unita]`, `not_null`: `[anno, ref_area, livello, indicatore, unita, valore]`, `min_rows`: 1000.
  - `mart_confronto_regione`: chiave `[anno, ref_area, indicatore, dettaglio, misura, unita]`, `not_null`: `[anno, ref_area, livello, indicatore, unita, valore, misura]`, `min_rows`: 1000.
  - `mart_confronto_citta`: chiave `[anno, ref_area, indicatore, dettaglio, misura, unita]`, `not_null`: `[anno, ref_area, livello, indicatore, unita, valore]`, `min_rows`: 100.

## Qualità

- Null in `mart_confronto_paese`: `dettaglio_label` 21500, `misura_label` 101022, `unita_label` 101022, `ref_area_paese` 3992, `dettaglio` 21500, `misura` 50549, `obs_status` 2644.
- Null in `mart_confronto_regione`: `dettaglio_label` 218458, `unita_label` 218458, `dettaglio` 9382.
- Null in `mart_confronto_citta`: `dettaglio_label` 35487, `misura_label` 41580, `dettaglio` 35487, `misura` 41580.

## Cautele

- Compose mart-only su tre grain (paese, regione TL2, città FUA) con schema unico: una riga per anno × ref_area × indicatore × dettaglio × misura × unità.
- Gli aggregati della fonte (media OCSE, UE, G7, ...) restano righe esplicite con `aggregato = true` e codice originale; non vengono unificati tra flow diversi.
- Il paniere di confronto è un filtro di lettura (`compose/oecd-confronto/support/peer_set.csv`), non un filtro cablato nei dati. Contratto completo in `docs/BENCHMARK_CONTRACT.md`.
- Componenti nullable della chiave: `mart_confronto_paese`: `dettaglio` 21500, `misura` 50549; `mart_confronto_regione`: `dettaglio` 9382; `mart_confronto_citta`: `dettaglio` 35487, `misura` 41580. L'unicità resta verificata (DuckDB raggruppa i NULL), ma `not_null` copre solo le colonne sempre valorizzate: i consumer che assumono una PK tutta non-null devono gestire questi NULL.
