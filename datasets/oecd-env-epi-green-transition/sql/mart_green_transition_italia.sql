-- mart_green_transition_italia.sql: Indicatori transizione verde Italia per anno
--
-- Il clean copre tutti i paesi della fonte: il mart resta ancorato all'Italia.
-- Granularità: 1 riga per (anno, ref_area, indicatore, unita).

SELECT
    anno,
    ref_area,
    paese,
    indicatore,
    indicatore_label,
    unita,
    valore
FROM clean_input
WHERE ref_area = 'ITA'
  AND unita = 'IX'  -- Indici (share, brevetti, etc.)
ORDER BY anno, indicatore
