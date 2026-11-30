# Contratto benchmark OECD

Stato: attivo (v2) · Dataset: `oecd_confronto` · Grain: paese, regione, città

## A cosa serve

`oecd-benchmark` non è un deposito di dataset: è il **metro esterno** del Lab.
Tutti gli altri repo coprono l'Italia; questo copre il confronto. Il contratto
esiste perché un benchmark senza regole produce confronti scelti a occhio, che
è il modo canonico di sbagliare in dati civici.

Il contratto risponde a quattro domande una volta sola: *quale grain*, *cosa è
un aggregato*, *come si sceglie il paniere di confronto*, *come si cita lo
snapshot*.

## Le tre tabelle

| Tabella | Grain | `ref_area` | Geografia |
|---|---|---|---|
| `mart_confronto_paese` | paese | ISO3 della fonte (`ITA`) | paesi + aggregati |
| `mart_confronto_regione` | regione | codice TL2 (`ITC4`) | regioni + aggregati |
| `mart_confronto_citta` | città | codice FUA (`IT001F`) | città |

Le tre tabelle condividono lo **stesso schema**. Cambia solo il contenuto e il
valore di `livello`.

## Schema canonico

| Colonna | Tipo | Regola |
|---|---|---|
| `anno` | INTEGER | anno di osservazione |
| `ref_area` | VARCHAR | codice della geografia **nella fonte** |
| `livello` | VARCHAR | `country` / `region` / `city` |
| `ref_area_paese` | VARCHAR | ISO3 del paese; NULL sugli aggregati |
| `territorio` | VARCHAR | label della geografia (paese, regione, città) |
| `indicatore` | VARCHAR | slug stabile del Lab (vedi elenco) |
| `indicatore_label` | VARCHAR | etichetta leggibile |
| `dettaglio` | VARCHAR | sotto-dimensione della fonte (inquinante, base prezzi, …); NULL se assente |
| `dettaglio_label` | VARCHAR | |
| `misura` | VARCHAR | codice `MEASURE` OECD, **non normalizzato**; NULL se assente |
| `misura_label` | VARCHAR | |
| `unita` | VARCHAR | codice `UNIT_MEASURE` OECD, **non convertito** |
| `unita_label` | VARCHAR | |
| `valore` | DOUBLE | |
| `obs_status` | VARCHAR | flag di qualità della fonte (`A` effettivo, `E` stima, `P` provvisorio, …). **NULL = osservazione non flaggata dalla fonte**, non "perso". Non scartarlo: distingue le code delle serie |
| `aggregato` | BOOLEAN | `true` se la riga è un aggregato dichiarato dalla fonte |
| `fonte_dataset` | VARCHAR | dataset OECD di origine |

Chiave: `(anno, ref_area, indicatore, dettaglio, misura, unita)`.

## Regole

1. **Un grain per tabella.** Paese, regione e città non convivono nella stessa
   colonna `ref_area`: i dati grezzi mescolano `ITA`, `ITC4` e `IT001F`, e un
   `GROUP BY` su quella colonna mescolerebbe tre ordini di grandezza diversi.
2. **L'aggregato è una riga, non un'assenza.** Medie e totali della fonte
   restano nel mart con `aggregato = true` e il codice originale.
3. **Nessuna unificazione di aggregati tra flow.** `OECD_REP` ha label
   "OECD average country", `OECD` ha label "OECD": non sono dimostrabilmente la
   stessa grandezza. Restano codici distinti finché non si verifica la codelist.
4. **Nessuna conversione di unità.** `unita` è il codice della fonte e sta nella
   chiave: lo stesso indicatore può avere più unità. Convertire è compito del
   consumer, non dello storage.
5. **Fette canoniche dichiarate.** Per ogni indicatore il compose seleziona una
   fetta esplicita (misura, unità, sotto-dimensione), visibile nel SQL e nata
   dai `mart_benchmark` già deliberati.
6. **La sotto-dimensione resta quella della fonte.** Il codice va in `dettaglio`:
   non si inventano slug nuovi per ogni codice della fonte. `misura` resta NULL
   dove il flow non ne ha una.
7. **Il peer set è policy, non storage.** Il mart conserva tutte le geografie.
   La selezione vive in `support/peer_set.csv` ed è un filtro di lettura.
8. **La geografia non si indovina.** Per regioni e città la fonte non espone il
   paese nel clean: `ref_area_paese` viene dalle lookup generate dal prefisso
   ISO2 del codice (`ITC4` → `IT` → Italia). Un prefisso sconosciuto **blocca
   la generazione** invece di produrre una classificazione a caso.
9. **Snapshot esplicito.** I dati sono partizionati per anno di run (oggi 2026).
   OECD rivede le serie: un confronto si cita con lo snapshot.

## Indicatori e fette canoniche

### Paese — `mart_confronto_paese`

| `indicatore` | Fonte | Fetta |
|---|---|---|
| `entrate_fiscali` | `oecd_tax_revenue` | `settore=S13`, `misura=TAX_REV`, `unita=PT_B1GQ`, `revenue_category=T_SPLIT` |
| `cuneo_fiscale` | `oecd_taxing_wages` | `tipo_famiglia=S_C0`, `reddito_principale=AW100` |
| `disoccupazione` | `oecd_unemployment` | `sesso=_T`, `eta=Y_GE15`, `aggiustamento=Y`; mensile → media annua |
| `spesa_sanitaria` | `oecd_health_expenditure` | `financing_scheme/provider/function_code/mode_provision=_T`, `price_base IN (V,_Z)` |
| `prezzi_azionari` | `oecd_share_prices` | `unita=IX`; mensile → media annua |
| `emissioni_inquinanti` | `oecd_air_emissions` | `misura=T_EM_MM`; `dettaglio` = inquinante |
| `foreste` | `oecd_forest` | tutte le misure; `dettaglio` = indicatore forestale |
| `transizione_verde` | `oecd_green_transition` | tutti gli indicatori; `dettaglio` = indicatore |

### Regione — `mart_confronto_regione`

| `indicatore` | Fonte | Fetta |
|---|---|---|
| `pil_regionale` | `oecd_regional_gdp` | `livello_territoriale=TL2`, `misura=GDP`, `attivita=_T`; `dettaglio` = base prezzi |
| `istruzione_terziaria` | `oecd_education_attainment` | `TL2`, `ISCED11_5T8`, `Y25T64`, `_T`, `operazione_statistica=MEAN` |

### Città — `mart_confronto_citta`

| `indicatore` | Fonte | Fetta |
|---|---|---|
| `pil_urbano` | `oecd_fua_economy` | `misura=GDP`, `livello=FUA` |
| `emissioni_ghg_urbane` | `oecd_fua_ghg` | `pollutante=GHG_TOTAL`, `unita=T_CO2E`, `livello=FUA` |

## Aggregati presenti

Sono classificati come aggregati nelle lookup: `OECD_REP`, `OECD`, `OECDE`,
`OECD_KEY_PART`, `EU`, `EU22OECD`, `EA`, `G7`, `W`, più i totali nazionali e i
codici NUTS `*ZZ`/`*ZZZ`. Nel **mart paese** questi codici sono righe con
`aggregato = true`; nel **mart regione** il filtro TL2 esclude i totali, quindi
non ci sono righe aggregate: la classificazione vive nella lookup, non nei dati.

## Peer set

`compose/oecd-confronto/support/peer_set.csv` (formato lungo `ref_area,peer_group`):

| Gruppo | Membri |
|---|---|
| `italia` | ITA |
| `core_eu` | ITA, DEU, FRA, ESP |
| `g7` | ITA, DEU, FRA, GBR, USA, JPN, CAN |

Uso tipico:

```sql
SELECT anno, ref_area, misura, valore
FROM read_parquet('…/mart_confronto_paese.parquet')
WHERE indicatore = 'cuneo_fiscale'
  AND unita = 'PT_WG_EARN_G'
  AND ref_area IN (SELECT ref_area FROM read_csv('…/peer_set.csv') WHERE peer_group = 'core_eu');
```

## Aggiungere un indicatore

1. Verificare che il dataset abbia il grain giusto e la colonna geografica nel clean.
2. Dimostrare l'unicità della fetta su `(anno, ref_area, indicatore, dettaglio, misura, unita)`.
3. Aggiungere il ramo al `UNION ALL` del mart corretto e la riga alla tabella sopra.
4. Se compaiono nuove geografie, rigenerare le lookup:
   `python scripts/generate_geo_lookup.py` e `python scripts/generate_geo_subnazionale.py`.
5. `make check && make test` + run del compose.

## Limiti noti

- **`UNIT_MULT` non è nel mart.** `unita` porta il codice della fonte
  (`T_CO2E`, `USD_PPP`), ma la scala (milioni, unità) sta in `UNIT_MULT` nel raw
  e oggi non viene trasportata. Finché non entra nel contratto, chi legge deve
  conoscere la convenzione dell'indicatore. È il primo candidato per la v2.1.
- **Aggregati non unificati** tra flow diversi: due righe "OCSE" possono essere
  grandezze diverse (vedi regola 3).
- **`territorio` non è univoco**: "London" esiste sia come `UK001F` sia come
  `CAN10F`. Per identificare una geografia usare `ref_area`, non il nome.
- **Serie aggregate con status misto**: disoccupazione e prezzi azionari sono
  mensili, la media annua prende `any_value(obs_status)`. Su 9 coppie
  anno/area i mesi hanno status diversi: lo status della riga annuale è
  indicativo, non rappresentativo.
- **Copertura disomogenea** per indicatore: 8 paesi per la sanità, 20-40 per il
  fisco, 1.188 città per le emissioni urbane. Non è un panel bilanciato.
- **I mart per-dataset non espongono `obs_status`**: solo il compose lo porta.
  Per filtrare stime/provvisori usare `oecd_confronto` (o il clean).
- **Grain regione solo TL2 nel mart**, anche se la lookup copre NUTS 1/2/3.

## Verifica

Le lookup geografiche **non stanno in git**: sono derivate dai clean e
rigenerate da `make generate-geo-lookup` (che `make run-compose` esegue prima
del compose). In git resta solo `peer_set.csv`, che è policy scritta a mano.

```bash
make check          # preflight di dataset e compose
make run-all        # dataset + lookup generate + compose (ordine corretto)
make test           # include il gate del contratto
```

Da solo, `toolkit run --config compose/...` fallisce se le lookup non sono
state generate: la ricetta che funziona è `make run-compose`.
