-- mart_confronto_regione.sql — superficie di confronto OECD, grano regione (TL2)
--
-- Contratto: docs/BENCHMARK_CONTRACT.md
-- Chiave: (anno, ref_area, indicatore, dettaglio, misura, unita).
--
-- Fette canoniche = quelle gia' deliberate nei mart_benchmark del repo:
--   * regional_gdp: TL2, GDP, attivita totale; `dettaglio` = base prezzi,
--     perche' correnti e costanti sono serie diverse sullo stesso codice.
--   * education_attainment: TL2, 25-64, totale, ISCED 5-8, media (non SE).
--
-- `ref_area` e' il codice TL2 della fonte (es. ITC4), non un ISO3: il grain
-- resta separato da quello paese. `ref_area_paese` riconduce alla nazione.

WITH geo AS (
    SELECT ref_area, aggregato, ref_area_paese
    FROM read_csv(
        '{support.geo_regioni.path}',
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
        ref_area,
        paese,
        'pil_regionale' AS indicatore,
        'PIL regionale' AS indicatore_label,
        prezzi AS dettaglio,
        CAST(NULL AS VARCHAR) AS dettaglio_label,
        misura,
        misura_label,
        unita,
        CAST(NULL AS VARCHAR) AS unita_label,
        unit_mult,
        valore,
        obs_status,
        'oecd_regional_gdp' AS fonte_dataset
    FROM '{support.regioni_gdp.clean}'
    WHERE livello_territoriale = 'TL2'
      AND misura = 'GDP'
      AND attivita = '_T'
),

istruzione AS (
    SELECT
        anno,
        ref_area,
        paese,
        'istruzione_terziaria' AS indicatore,
        'Istruzione terziaria (25-64)' AS indicatore_label,
        CAST(NULL AS VARCHAR) AS dettaglio,
        CAST(NULL AS VARCHAR) AS dettaglio_label,
        misura,
        misura_label,
        unita,
        CAST(NULL AS VARCHAR) AS unita_label,
        unit_mult,
        valore,
        obs_status,
        'oecd_education_attainment' AS fonte_dataset
    FROM '{support.istruzione.clean}'
    WHERE livello_territoriale = 'TL2'
      AND educazione = 'ISCED11_5T8'
      AND eta = 'Y25T64'
      AND sesso = '_T'
      AND operazione_statistica = 'MEAN'
),

unione AS (
    SELECT * FROM gdp
    UNION ALL SELECT * FROM istruzione
)

SELECT
    u.anno,
    u.ref_area,
    'region' AS livello,
    g.ref_area_paese,
    u.paese AS territorio,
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
ORDER BY u.indicatore, u.dettaglio, u.anno, u.ref_area, u.unita
