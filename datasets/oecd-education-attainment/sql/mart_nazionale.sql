-- mart_nazionale.sql — istruzione terziaria: riga nazionale italiana
--
-- La dashboard legge la riga CTRY (Italia) per il KPI nazionale; `mart_italia`
-- resta al livello TL2 per non mescolare livelli territoriali diversi.

SELECT
    anno,
    ref_area,
    paese,
    livello_territoriale,
    tipo_territorio,
    misura,
    misura_label,
    eta,
    eta_label,
    sesso,
    sesso_label,
    educazione,
    educazione_label,
    unita,
    valore
FROM clean_input
WHERE ref_area = 'ITA'
  AND livello_territoriale = 'CTRY'
  AND educazione = 'ISCED11_5T8'
  AND eta IN ('Y25T64', 'Y25T34')
  AND sesso = '_T'
  AND operazione_statistica = 'MEAN'
ORDER BY anno, eta
