-- mart_confronto_citta.sql — superficie di confronto OECD, grano città (FUA)
--
-- Contratto: docs/BENCHMARK_CONTRACT.md
-- Chiave: (anno, ref_area, indicatore, dettaglio, misura, unita).
--
-- `ref_area` e' il codice FUA della fonte (es. IT001F = Roma). La fonte non
-- espone il paese nel clean: `ref_area_paese` arriva dalla lookup generata
-- dal prefisso ISO2 del codice, non da un'assunzione a mano.
--
-- Fette canoniche = quelle dei mart_benchmark del repo:
--   * fua_economy: misura GDP, livello FUA.
--   * fua_ghg: GHG_TOTAL in tonnellate CO2eq, livello FUA.

WITH geo AS (
    SELECT ref_area, aggregato, ref_area_paese
    FROM read_csv(
        '{support.geo_citta.path}',
        header = true,
        columns = {
            'ref_area': 'VARCHAR',
            'livello': 'VARCHAR',
            'aggregato': 'BOOLEAN',
            'ref_area_paese': 'VARCHAR',
            'nota': 'VARCHAR'
        }
    )
),

gdp AS (
    SELECT
        anno,
        fua_code AS ref_area,
        citta,
        'pil_urbano' AS indicatore,
        'PIL urbano (FUA)' AS indicatore_label,
        CAST(NULL AS VARCHAR) AS dettaglio,
        CAST(NULL AS VARCHAR) AS dettaglio_label,
        misura,
        misura_label,
        unita,
        unita_label,
        unit_mult,
        valore,
        obs_status,
        'oecd_fua_economy' AS fonte_dataset
    FROM '{support.fua_gdp.clean}'
    WHERE misura = 'GDP'
      AND livello = 'FUA'
),

ghg AS (
    SELECT
        anno,
        fua_code AS ref_area,
        citta,
        'emissioni_ghg_urbane' AS indicatore,
        'Emissioni GHG urbane' AS indicatore_label,
        pollutante AS dettaglio,
        pollutante_label AS dettaglio_label,
        CAST(NULL AS VARCHAR) AS misura,
        CAST(NULL AS VARCHAR) AS misura_label,
        unita,
        unita_label,
        unit_mult,
        valore,
        obs_status,
        'oecd_fua_ghg' AS fonte_dataset
    FROM '{support.fua_ghg.clean}'
    WHERE pollutante = 'GHG_TOTAL'
      AND unita = 'T_CO2E'
      AND livello = 'FUA'
),

unione AS (
    SELECT * FROM gdp
    UNION ALL SELECT * FROM ghg
)

SELECT
    u.anno,
    u.ref_area,
    'city' AS livello,
    g.ref_area_paese,
    u.citta AS territorio,
    u.indicatore,
    u.indicatore_label,
    u.dettaglio,
    u.dettaglio_label,
    u.misura,
    u.misura_label,
    u.unita,
    u.unita_label,
    u.unit_mult,
    u.valore,
    u.obs_status,
    COALESCE(g.aggregato, TRUE) AS aggregato,
    u.fonte_dataset
FROM unione AS u
LEFT JOIN geo AS g USING (ref_area)
ORDER BY u.indicatore, u.anno, u.ref_area, u.unita
