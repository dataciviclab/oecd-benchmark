-- mart_settori.sql — emissioni GHG per settore: media delle FUA italiane
--
-- La pagina "Emissioni per settore" mostra la media italiana per inquinante
-- (escluso il totale GHG_TOTAL), non il dettaglio per singola città.

SELECT
    anno,
    pollutante,
    pollutante_label,
    unita,
    AVG(valore) AS valore
FROM clean_input
WHERE fua_code LIKE 'IT%F'
  AND livello = 'FUA'
  AND unita = 'T_CO2E'
  AND pollutante <> 'GHG_TOTAL'
GROUP BY anno, pollutante, pollutante_label, unita
ORDER BY anno, valore
