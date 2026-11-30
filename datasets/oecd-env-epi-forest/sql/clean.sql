-- clean.sql: OECD ENV.EPI — Forest (multi-paese)
--
-- Fonte: OECD.ENV.EPI / DSD_FOREST. Nessun filtro geografico: il dataset copre
-- tutti i paesi della fonte (il filtro REF_AREA=ITA e' stato rimosso).

SELECT
    cast_int(TIME_PERIOD) AS anno,
    normalize_string(REF_AREA) AS ref_area,
    normalize_string(REF_AREA_label) AS paese,
    normalize_string(MEASURE) AS indicatore,
    normalize_string(MEASURE_label) AS indicatore_label,
    normalize_string(UNIT_MEASURE) AS unita,
    normalize_string(UNIT_MULT) AS unit_mult,
    normalize_string(OBS_STATUS) AS obs_status,
    cast_double(OBS_VALUE) AS valore
FROM raw_input
WHERE TIME_PERIOD IS NOT NULL
  AND OBS_VALUE IS NOT NULL
ORDER BY anno, ref_area, indicatore
