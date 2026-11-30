-- mart_emissioni_italia.sql: Emissioni Italia per inquinante e anno
--
-- Il clean copre tutti i paesi della fonte: il mart resta ancorato all'Italia.
-- Granularità: 1 riga per (anno, ref_area, inquinante, misura, unita).

SELECT
    anno,
    ref_area,
    paese,
    inquinante,
    inquinante_label,
    misura,
    unita,
    valore
FROM clean_input
WHERE ref_area = 'ITA'
  AND misura = 'T_EM_MM'  -- Total emissions, mass balance
  AND unita = 'KG_PS'     -- Kg per unit GDP (PPP)
ORDER BY anno, inquinante
