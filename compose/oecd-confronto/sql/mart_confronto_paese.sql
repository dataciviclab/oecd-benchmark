-- mart_confronto_paese.sql — superficie di confronto OECD, grano paese
--
-- Contratto: docs/BENCHMARK_CONTRACT.md
-- Una riga per (anno, ref_area, indicatore, dettaglio, misura, unita).
--
-- Regole applicate:
--   1. Fette canoniche = quelle deliberate in ciascun mart_benchmark del repo,
--      MA senza il filtro peer cablato: qui entrano tutti i paesi della fonte.
--   2. Gli aggregati della fonte (OECD_REP, OECD, EU, EA, G7, OECDE,
--      OECD_KEY_PART, W, EU22OECD) restano righe esplicite con
--      aggregato = true. Non vengono unificati tra flow diversi: label diverse,
--      semantica non dimostrabilmente identica.
--   3. Nessuna conversione di unita': `unita` e' codice della fonte e sta nella
--      chiave. Convertire e' compito del consumer, non dello storage.
--   4. Le serie mensili (disoccupazione, prezzi azionari) sono aggregate ad anno
--      con media aritmetica: stessa scelta gia' fatta dai mart_benchmark.
--   5. `dettaglio` porta la sotto-dimensione dei flow che ne hanno una
--      (inquinante, indicatore forestale, indicatore di transizione): cosi' il
--      nome della dimensione resta quello della fonte, senza inventare slug.

WITH geo AS (
    SELECT ref_area, aggregato
    FROM read_csv(
        '{support.geo.path}',
        header = true,
        columns = {
            'ref_area': 'VARCHAR',
            'livello': 'VARCHAR',
            'aggregato': 'BOOLEAN',
            'paese': 'VARCHAR',
            'nota': 'VARCHAR'
        }
    )
),

-- Entrate fiscali totali in % del PIL (settore S13, T_SPLIT).
entrate AS (
    SELECT
        anno,
        ref_area,
        paese,
        'entrate_fiscali' AS indicatore,
        'Entrate fiscali totali' AS indicatore_label,
        CAST(NULL AS VARCHAR) AS dettaglio,
        CAST(NULL AS VARCHAR) AS dettaglio_label,
        misura,
        misura_label,
        unita,
        unita_label,
        unit_mult,
        valore,
        obs_status,
        'oecd_tax_revenue' AS fonte_dataset
    FROM '{support.entrate_fiscali.clean}'
    WHERE settore = 'S13'
      AND misura = 'TAX_REV'
      AND unita = 'PT_B1GQ'
      AND revenue_category = 'T_SPLIT'
),

-- Cuneo fiscale: lavoratore singolo, 100% del salario medio.
cuneo AS (
    SELECT
        anno,
        ref_area,
        paese,
        'cuneo_fiscale' AS indicatore,
        'Cuneo fiscale' AS indicatore_label,
        CAST(NULL AS VARCHAR) AS dettaglio,
        CAST(NULL AS VARCHAR) AS dettaglio_label,
        misura,
        misura_label,
        unita,
        unita_label,
        unit_mult,
        valore,
        obs_status,
        'oecd_taxing_wages' AS fonte_dataset
    FROM '{support.cuneo_fiscale.clean}'
    WHERE tipo_famiglia = 'S_C0'
      AND reddito_principale = 'AW100'
),

-- Disoccupazione: totale, 15+, destagionalizzata. Mensile -> media annua.
disoccupazione AS (
    SELECT
        anno,
        ref_area,
        any_value(paese) AS paese,
        'disoccupazione' AS indicatore,
        'Tasso di disoccupazione' AS indicatore_label,
        CAST(NULL AS VARCHAR) AS dettaglio,
        CAST(NULL AS VARCHAR) AS dettaglio_label,
        misura,
        any_value(misura_label) AS misura_label,
        unita,
        any_value(unita_label) AS unita_label,
        any_value(unit_mult) AS unit_mult,
        AVG(valore) AS valore,
        any_value(obs_status) AS obs_status,
        'oecd_unemployment' AS fonte_dataset
    FROM '{support.disoccupazione.clean}'
    WHERE sesso = '_T'
      AND eta = 'Y_GE15'
      AND unita = 'PT_LF_SUB'
      AND aggiustamento = 'Y'
    GROUP BY anno, ref_area, misura, unita
),

-- Spesa sanitaria totale, schema di finanziamento totale, prezzi correnti.
sanita AS (
    SELECT
        anno,
        ref_area,
        paese,
        'spesa_sanitaria' AS indicatore,
        'Spesa sanitaria' AS indicatore_label,
        CAST(NULL AS VARCHAR) AS dettaglio,
        CAST(NULL AS VARCHAR) AS dettaglio_label,
        misura,
        misura_label,
        unita,
        unita_label,
        unit_mult,
        valore,
        obs_status,
        'oecd_health_expenditure' AS fonte_dataset
    FROM '{support.spesa_sanitaria.clean}'
    WHERE misura = 'EXP_HEALTH'
      AND financing_scheme = '_T'
      AND provider = '_T'
      AND function_code = '_T'
      AND mode_provision = '_T'
      AND price_base IN ('V', '_Z')
),

-- Prezzi azionari: indice. Mensile -> media annua.
prezzi AS (
    SELECT
        anno,
        ref_area,
        any_value(paese) AS paese,
        'prezzi_azionari' AS indicatore,
        'Prezzi azionari' AS indicatore_label,
        CAST(NULL AS VARCHAR) AS dettaglio,
        CAST(NULL AS VARCHAR) AS dettaglio_label,
        misura,
        CAST(NULL AS VARCHAR) AS misura_label,
        unita,
        CAST(NULL AS VARCHAR) AS unita_label,
        any_value(unit_mult) AS unit_mult,
        AVG(valore) AS valore,
        any_value(obs_status) AS obs_status,
        'oecd_share_prices' AS fonte_dataset
    FROM '{support.prezzi_azionari.clean}'
    WHERE unita = 'IX'
    GROUP BY anno, ref_area, misura, unita
),

-- Emissioni inquinanti atmosferiche: totale (T_EM_MM), per inquinante.
-- Il dettaglio e' l'inquinante (CO, NOX, PM2_5, ...), non un indice composto.
emissioni AS (
    SELECT
        anno,
        ref_area,
        paese,
        'emissioni_inquinanti' AS indicatore,
        'Emissioni inquinanti atmosferiche' AS indicatore_label,
        inquinante AS dettaglio,
        inquinante_label AS dettaglio_label,
        misura,
        CAST(NULL AS VARCHAR) AS misura_label,
        unita,
        CAST(NULL AS VARCHAR) AS unita_label,
        unit_mult,
        valore,
        obs_status,
        'oecd_air_emissions' AS fonte_dataset
    FROM '{support.emissioni.clean}'
    WHERE misura = 'T_EM_MM'
),

-- Indicatori forestali: il dettaglio e' l'indicatore (FELL_TOT, GINCR, ...).
foreste AS (
    SELECT
        anno,
        ref_area,
        paese,
        'foreste' AS indicatore,
        'Indicatori forestali' AS indicatore_label,
        indicatore AS dettaglio,
        indicatore_label AS dettaglio_label,
        CAST(NULL AS VARCHAR) AS misura,
        CAST(NULL AS VARCHAR) AS misura_label,
        unita,
        CAST(NULL AS VARCHAR) AS unita_label,
        unit_mult,
        valore,
        obs_status,
        'oecd_forest' AS fonte_dataset
    FROM '{support.foreste.clean}'
),

-- Transizione verde: il dettaglio e' l'indicatore (ODA_*, brevetti, ...).
transizione AS (
    SELECT
        anno,
        ref_area,
        paese,
        'transizione_verde' AS indicatore,
        'Transizione verde' AS indicatore_label,
        indicatore AS dettaglio,
        indicatore_label AS dettaglio_label,
        CAST(NULL AS VARCHAR) AS misura,
        CAST(NULL AS VARCHAR) AS misura_label,
        unita,
        CAST(NULL AS VARCHAR) AS unita_label,
        unit_mult,
        valore,
        obs_status,
        'oecd_green_transition' AS fonte_dataset
    FROM '{support.transizione.clean}'
),

unione AS (
    SELECT * FROM entrate
    UNION ALL SELECT * FROM cuneo
    UNION ALL SELECT * FROM disoccupazione
    UNION ALL SELECT * FROM sanita
    UNION ALL SELECT * FROM prezzi
    UNION ALL SELECT * FROM emissioni
    UNION ALL SELECT * FROM foreste
    UNION ALL SELECT * FROM transizione
)

SELECT
    u.anno,
    u.ref_area,
    'country' AS livello,
    CASE WHEN COALESCE(g.aggregato, FALSE) THEN NULL ELSE u.ref_area END AS ref_area_paese,
    COALESCE(u.paese, g.ref_area) AS territorio,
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
    COALESCE(g.aggregato, FALSE) AS aggregato,
    u.fonte_dataset
FROM unione AS u
LEFT JOIN geo AS g USING (ref_area)
ORDER BY u.indicatore, u.dettaglio, u.anno, u.ref_area, u.misura, u.unita
