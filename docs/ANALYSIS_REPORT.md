# OECD — analisi corrente

**Snapshot dati**: run 2026 · **Fonte**: OECD Data Explorer (SDMX) · **Superficie**:
`oecd_confronto` (tre mart paese/regione/città, schema unico)

> Questo documento sostituisce il report del 2026-09-27, che copriva 5 dataset su
> 12 ed era costruito sui mart per-dataset. I numeri qui sotto vengono da
> `mart_confronto_*`, quindi sono riproducibili con una query.

## Metodo

- **Fette canoniche** dichiarate in [`BENCHMARK_CONTRACT.md`](BENCHMARK_CONTRACT.md):
  niente indicatori scelti a occhio, ogni serie è una fetta esplicita.
- **Aggregati come righe**: la media OCSE resta una riga con `aggregato = true` e
  il codice della fonte (`OECD_REP`, `OECD`, …). Le due sigle non sono la stessa
  grandezza e non vengono unificate.
- **`obs_status`** è esposto: `A` effettivo, `E` stima, `P` provvisorio, `D`
  differenza, `N` non applicabile. Dove riporto un anno lo indico.
- Unità **non convertite**: `unita` è il codice della fonte e `unit_mult` la
  scala (`6` = milioni). I valori nei mart sono grezzi: vanno moltiplicati per
  `10^unit_mult` per leggerli nell'unità fisica.

## 1. Cuneo fiscale: alto, ma non il più alto

Lavoratore singolo, 100% del salario medio, % del costo del lavoro (2025, `A`):

| Paese | Cuneo |
|---|---|
| Germania | 49,3 |
| Francia | 47,2 |
| **Italia** | **45,8** |
| Spagna | 41,4 |
| Media OCSE (`OECD_REP`) | 35,1 |

L'Italia sta 10,7 punti sopra la media OCSE, ma **sotto** Germania e Francia. Nel
2000 era il contrario: Italia 47,1 contro Germania 52,9 e Francia 50,4. In
venticinque anni l'Italia è scesa di 1,3 punti, Germania e Francia di 3,6 e 3,2.

## 2. Sanità: l'Italia è ultima del gruppo

Spesa sanitaria in % del PIL (2024):

| Paese | % PIL |
|---|---|
| USA | 17,2 |
| Germania | 12,2 |
| Canada | 11,5 |
| Francia | 11,3 |
| Regno Unito | 11,1 |
| Giappone | 10,4 |
| Spagna | 9,2 |
| **Italia** | **8,5** |

3,7 punti sotto la Germania. Il dato 2025 esiste ma è `P` (provvisorio): Italia
8,4, Germania 12,7.

## 3. Disoccupazione: il quadro si è ribaltato

2026, tasso totale destagionalizzato:

| Area | Tasso | Stato |
|---|---|---|
| Germania | 4,0 | `A` |
| USA | 4,2 | `A` |
| **Italia** | **5,9** | `A` |
| Francia | 8,3 | `A` |
| Spagna | 10,2 | `A` |
| G7 | 4,5 | `E` |
| OCSE | 5,0 | `E` |

L'Italia è sopra la media OCSE ma **sotto** Francia e Spagna: nel confronto
europeo la "maglia nera" non regge più. Gli aggregati G7/OCSE sono stime.

## 4. Entrate fiscali: sopra la Germania

% del PIL (2022, fonte OECD v2.0): Francia 45,9 · **Italia 42,0** · Germania 38,6 · Spagna 36,8 ·
Regno Unito 34,4 · USA 28,0. L'aggregato `OECD_REP` è 33,9 nel 2022. I valori
2022 sono stati rivisti rispetto alla v1.0 del dataflow (`T_SPLIT` → `_T`).

## 5. Ambiente e innovazione

**Emissioni PM2,5 per unità di PIL** (2024, kg per unità di PIL PPP):
Germania 0,88 · Regno Unito 0,78 · Spagna 1,84 · **Italia 2,07** · Francia 2,52 ·
USA 12,1 (2023). L'Italia è nella fascia alta europea, ma lontana dagli USA.

**Brevetti rinnovabili per milione di abitanti** (2023): Germania 1,87 ·
Giappone 1,37 · Spagna 1,37 · Francia 1,08 · media OCSE 1,03 · USA 0,81 ·
**Italia 0,65**.

## 6. Sotto il livello paese

**PIL pro capite regionale**, 2024, USD PPP a prezzi correnti:
Île-de-France 99.974 · Baviera 84.631 · **Lombardia 82.446** ·
Baden-Württemberg 81.796 · Catalogna 65.421.

**Emissioni urbane GHG**, 2022, Mt CO2eq: Londra 37,0 · Parigi 36,1 ·
Berlino 23,7 · **Roma 20,0** · Madrid 18,8.

## Limiti noti

- **Scala da applicare a mano**: `unit_mult` è nel mart, ma i valori non sono
  riscalati. Roma 2022 vale 19,97 con `unit_mult = 6`, cioè 19,97 milioni di
  tonnellate, non 19,97 tonnellate. Un consumer che ignora `unit_mult` sbaglia
  di sei ordini di grandezza.
- **Aggregati non unificati** tra flow diversi: due righe "OCSE" possono essere
  grandezze diverse.
- **Copertura per indicatore**: le entrate fiscali coprono 20 paesi, la sanità 8
  (G7 + Spagna), le città 1.188 FUA. Non è un panel completo.
- **Revisioni**: OECD rivede le serie. Ogni numero vale per lo snapshot 2026.

## Riprodurre

```sql
-- cuneo fiscale, peer set core_eu + media OCSE
SELECT anno, ref_area, round(valore, 1) AS cuneo
FROM read_parquet('out/data/mart/oecd_confronto/2026/mart_confronto_paese.parquet')
WHERE indicatore = 'cuneo_fiscale' AND misura = 'AV_TW' AND unita = 'PT_COS_LB'
  AND anno = 2025
  AND (ref_area IN ('ITA','DEU','FRA','ESP') OR ref_area = 'OECD_REP')
ORDER BY cuneo DESC;
```

> Nota: `PT_COS_LB` è l'unità usata nei numeri sopra (costo del lavoro). Se la
> query non torna, controlla l'unità: il mart non converte.
