# OECD Benchmark

**Come si confronta l'Italia con i principali paesi OCSE su emissioni, PIL, salute, istruzione, lavoro e fisco?**

Questi dati rispondono a domande concrete: quanto inquina Roma rispetto a Londra? Quanto spende l'Italia in sanità rispetto alla Germania? Qual è il tasso di disoccupazione italiano rispetto alla media OCSE?

## Cosa contengono

| Dataset | Righe (clean) | Periodo | Copertura | Unità | Granularità |
|---|---|---|---|---|---|
| Emissioni GHG (FUA) | 1.592.640 | 1990–2024 | Mondo (2.528 FUA) | t CO₂ eq | Città |
| Emissioni inquinanti (EPI) | 193.058 | 1990–2024 | Mondo (60 aree) | t, indici | Nazionale |
| Foreste | 4.285 | 1950–2024 | Mondo (41 aree) | m³, % | Nazionale |
| Transizione verde | 46.264 | 1990–2024 | Mondo (92 aree) | mista | Nazionale |
| PIL FUA | 57.331 | 2000–2023 | Europa (553 FUA) | USD PPP | Città |
| PIL Regionale | 966.741 | 1980–2025 | Mondo (3.398 regioni) | USD PPP | Regioni |
| Spesa Sanitaria | 2.466.028 | 1970–2025 | 8 paesi OCSE (G7 + Spagna) | % PIL, USD PPP | Nazionale |
| Istruzione | 328.485 | 2000–2025 | Mondo (952 regioni) | % | Regioni |
| Disoccupazione | 323.721 | 1953–2026 | OCSE (43 aree) | % | Nazionale |
| Entrate Fiscali | 1.554.945 | 1955–2025 | OCSE (41 aree) | % PIL | Nazionale |
| Cuneo Fiscale | 123.968 | 2000–2025 | OCSE (40 aree) | % | Nazionale |
| Prezzi Azionari | 4.669 | 1955–2026 | Italia + 5 benchmark | Indice 2015=100 | Nazionale |

> **Nota metriche**: `Righe (clean)` = righe del parquet **clean** pubblicato (non dei mart). La colonna è cambiata rispetto alle versioni precedenti (che riportavano i mart): i numeri non sono confrontabili col passato.

> **Nota copertura**: `oecd_air_emissions`, `oecd_forest` e `oecd_green_transition` erano limitati all'Italia da un filtro `REF_AREA=ITA` nel fetch. Il filtro è stato rimosso: ora coprono tutti i paesi della fonte. I mart `*_italia` restano ancorati all'Italia.

> **Nota unità**: Entrate fiscali sono espresse come **% del PIL** (`revenue_category=_T`, settore S13; in v1.0 il codice totale era `T_SPLIT`). Non più miliardi EUR — il cambio rende il confronto internazionale diretto.

**Fonte**: [OECD Data Explorer](https://data-explorer.oecd.org/) — SDMX API pubblica, nessuna chiave richiesta.

## Esempi di domande

- Quanto inquina la Lombardia rispetto alla Baviera?
- Come si confronta la spesa sanitaria italiana con quella tedesca?
- Qual è il tasso di disoccupazione giovanile italiano rispetto alla media OCSE?
- Quanto incide il cuneo fiscale sul reddito da lavoro in Italia vs Germania?
- Come è cambiata la composizione delle entrate fiscali italiane in 20 anni?

## Superficie di confronto (`oecd_confronto`)

I dataset qui sopra hanno schemi diversi (paese / regione / città). Il compose
`compose/oecd-confronto/` produce **tre tabelle con lo stesso schema**, una per
grain:

| Tabella | Grain | Esempio di `ref_area` |
|---|---|---|
| `mart_confronto_paese` | paese | `ITA` |
| `mart_confronto_regione` | regione (TL2) | `ITC4` |
| `mart_confronto_citta` | città (FUA) | `IT001F` |

```
anno, ref_area, livello, ref_area_paese, territorio, indicatore, dettaglio,
misura, unita, valore, aggregato, fonte_dataset, ...
```

Gli aggregati della fonte (media OCSE, UE, G7, ...) restano righe esplicite con
`aggregato = true`, con il codice originale: non vengono unificati tra flow
diversi. Il paniere di confronto è un filtro di lettura
(`compose/oecd-confronto/support/peer_set.csv`), non un filtro cablato nei dati.

Contratto completo, regole e ricetta per aggiungere un indicatore:
[`docs/BENCHMARK_CONTRACT.md`](docs/BENCHMARK_CONTRACT.md).

```sql
SELECT anno, ref_area, misura, valore
FROM read_parquet('out/data/mart/oecd_confronto/2026/mart_confronto_paese.parquet')
WHERE indicatore = 'cuneo_fiscale'
  AND unita = 'PT_WG_EARN_G'
  AND ref_area IN ('ITA', 'DEU', 'FRA', 'ESP');
```

## Come accedere

### Dashboard interattiva
```bash
cd oecd-benchmark
pip install -e ".[dashboard]"
streamlit run dashboard/app.py
```

Oppure in container (il build context è la radice del repo):
```bash
docker build -f dashboard/Dockerfile -t oecd-dashboard .
docker run --rm -p 8501:8501 oecd-dashboard
```

La pagina **Confronto internazionale** legge `oecd_confronto`: un indicatore,
il paniere di `peer_set.csv`, i tre grain (paese, regione, città).

### Query SQL (DuckDB)
```python
import duckdb
duckdb.sql("SELECT * FROM read_parquet('out/data/mart/oecd_fua_ghg/2026/mart_italia.parquet')")
```

### Parquet (download diretto)
I dati processati sono in `out/data/mart/` e `out/data/clean/` — file Parquet leggibili da qualsiasi tool (DuckDB, pandas, Polars, DuckDB).

## Approfondimenti

- [Discussion](https://github.com/dataciviclab/oecd-benchmark/discussions) — domande, suggerimenti, idee
- [Analisi OECD](docs/ANALYSIS_REPORT.md) — principali findings dai dati
- [Intelligence OECD](docs/OECD_INTELLIGENCE.md) — note tecniche sull'API e strategia di selezione dataset

## Partecipa

- **Hai una domanda** su questi dati? Aprila nelle [Discussion](https://github.com/dataciviclab/oecd-benchmark/discussions)
- **Hai trovato un errore**? Apri un'issue
- **Vuoi aggiungere un dataset**? Guarda `CONTRIBUTING.md`

## Licenza

[MIT](LICENSE)

---

[DataCivicLab](https://dataciviclab.org/) · Dati aperti per il bene comune
