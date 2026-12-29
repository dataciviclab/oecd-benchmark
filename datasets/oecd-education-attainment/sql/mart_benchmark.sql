-- mart_benchmark.sql: Istruzione — Italia vs OCSE vs G7
--
-- Confronto percentuale popolazione con istruzione terziaria.
-- operazione_statistica='MEAN' esclude gli errori standard (SE), che altrimenti
-- finivano mescolati alle medie sulla stessa chiave.

SELECT
    anno,
    ref_area,
    paese,
    livello_territoriale,
    misura,
    eta,
    sesso,
    educazione,
    unita,
    valore
FROM clean_input
WHERE livello_territoriale = 'TL2'
  AND educazione = 'ISCED11_5T8'
  AND eta IN ('Y25T64', 'Y25T34')
  AND sesso = '_T'
  AND operazione_statistica = 'MEAN'
ORDER BY anno, ref_area
