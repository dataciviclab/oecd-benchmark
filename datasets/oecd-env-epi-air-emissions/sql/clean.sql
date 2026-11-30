-- clean.sql: OECD ENV.EPI — Air Emissions (multi-paese)
--
-- Fonte: OECD.ENV.EPI / DSD_AIR_EMISSIONS. Nessun filtro geografico: il dataset
-- copre tutti i paesi della fonte (il filtro REF_AREA=ITA e' stato rimosso).

SELECT
    cast_int(TIME_PERIOD) AS anno,
    normalize_string(REF_AREA) AS ref_area,
    normalize_string(REF_AREA_label) AS paese,
    normalize_string(POLLUTANT) AS inquinante,
    normalize_string(POLLUTANT_label) AS inquinante_label,
    normalize_string(MEASURE) AS misura,
    normalize_string(UNIT_MEASURE) AS unita,
    normalize_string(UNIT_MULT) AS unit_mult,
    normalize_string(OBS_STATUS) AS obs_status,
    cast_double(OBS_VALUE) AS valore
FROM raw_input
WHERE TIME_PERIOD IS NOT NULL
  AND OBS_VALUE IS NOT NULL
ORDER BY anno, ref_area, inquinante
