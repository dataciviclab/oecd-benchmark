"""Gate del contratto benchmark OECD.

Verifica due livelli:

1. **Config** (sempre, senza dati): lookup geografiche, peer set e coerenza tra
   `dataset.yml` e i SQL del compose. Questo gira in CI su PR.
2. **Artifact** (se i mart locali esistono): schema, chiave, regola aggregati e
   copertura delle lookup. Saltato quando i mart non sono stati costruiti.

Il contratto e' in `docs/BENCHMARK_CONTRACT.md`.
"""

from __future__ import annotations

import csv
import pathlib
import re

import duckdb
import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
COMPOSE_DIR = ROOT / "compose" / "oecd-confronto"
COMPOSE_YML = COMPOSE_DIR / "dataset.yml"
COMPOSE_SQL_DIR = COMPOSE_DIR / "sql"
SUPPORT_DIR = COMPOSE_DIR / "support"
MART_ROOT = ROOT / "out" / "data" / "mart" / "oecd_confronto"

CONTRACT_COLUMNS = [
    "anno",
    "ref_area",
    "livello",
    "ref_area_paese",
    "territorio",
    "indicatore",
    "indicatore_label",
    "dettaglio",
    "dettaglio_label",
    "misura",
    "misura_label",
    "unita",
    "unita_label",
    "unit_mult",
    "valore",
    "obs_status",
    "aggregato",
    "fonte_dataset",
]
CONTRACT_KEY = ["anno", "ref_area", "indicatore", "dettaglio", "misura", "unita"]

MARTS = {
    "mart_confronto_paese": {
        "livello": "country",
        "lookup": "geo_lookup.csv",
        "indicatori": {
            "entrate_fiscali",
            "cuneo_fiscale",
            "disoccupazione",
            "spesa_sanitaria",
            "prezzi_azionari",
            "emissioni_inquinanti",
            "foreste",
            "transizione_verde",
        },
    },
    "mart_confronto_regione": {
        "livello": "region",
        "lookup": "geo_regioni.csv",
        "indicatori": {"pil_regionale", "istruzione_terziaria"},
    },
    "mart_confronto_citta": {
        "livello": "city",
        "lookup": "geo_citta.csv",
        "indicatori": {"pil_urbano", "emissioni_ghg_urbane"},
    },
}

ISO3 = re.compile(r"^[A-Z]{3}$")


def _load_yaml(path: pathlib.Path) -> dict:
    with open(path) as f:
        return yaml.safe_load(f)


def _load_csv(path: pathlib.Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _require_support(name: str) -> pathlib.Path:
    """Le lookup geo sono generate (gitignorate): salta se non ci sono."""
    path = SUPPORT_DIR / name
    if not path.exists():
        pytest.skip(f"{name} non generato: esegui `make generate-geo-lookup`")
    return path


def _mart_path(table: str) -> pathlib.Path | None:
    candidates = sorted(MART_ROOT.glob(f"*/{table}.parquet"))
    return candidates[-1] if candidates else None


# -- Livello 1: config, nessun dato richiesto ---------------------------------


@pytest.mark.contract
class TestGeoLookup:
    def test_paesi_esiste_e_unico(self):
        rows = _load_csv(_require_support("geo_lookup.csv"))
        assert rows, "geo_lookup.csv vuota"
        codes = [r["ref_area"] for r in rows]
        assert len(codes) == len(set(codes)), "ref_area duplicato in geo_lookup"

    def test_paesi_iso3_coerenti(self):
        for row in _load_csv(_require_support("geo_lookup.csv")):
            is_country = bool(ISO3.match(row["ref_area"]))
            expected = "country" if is_country else "aggregate"
            assert row["livello"] == expected, f"{row['ref_area']}: livello {row['livello']}"
            assert row["aggregato"] == ("false" if is_country else "true"), (
                f"{row['ref_area']}: aggregato incoerente con livello"
            )

    def test_paesi_aggregati_hanno_nota(self):
        for row in _load_csv(_require_support("geo_lookup.csv")):
            if row["aggregato"] == "true":
                assert row["nota"], f"{row['ref_area']}: aggregato senza nota di provenienza"

    @pytest.mark.parametrize("lookup", ["geo_regioni.csv", "geo_citta.csv"])
    def test_subnazionali_coerenti(self, lookup):
        rows = _load_csv(_require_support(lookup))
        assert rows, f"{lookup} vuota"
        codes = [r["ref_area"] for r in rows]
        assert len(codes) == len(set(codes)), f"ref_area duplicato in {lookup}"
        paesi = {r["ref_area"]: r for r in _load_csv(_require_support("geo_lookup.csv"))}
        for row in rows:
            if row["aggregato"] == "true":
                assert not row["ref_area_paese"], f"{row['ref_area']}: aggregato con ref_area_paese"
                assert row["nota"], f"{row['ref_area']}: aggregato senza nota"
            else:
                iso = row["ref_area_paese"]
                assert ISO3.match(iso), f"{row['ref_area']}: ref_area_paese {iso!r} non ISO3"
                # Se il paese ha un dataset a livello paese, deve essere un paese
                # (non un aggregato) in geo_lookup.
                if iso in paesi:
                    assert paesi[iso]["aggregato"] == "false", (
                        f"{row['ref_area']}: ref_area_paese {iso} e' un aggregato"
                    )


@pytest.mark.contract
class TestPeerSet:
    def test_membri_esistono_e_sono_paesi(self):
        geo = {r["ref_area"]: r for r in _load_csv(_require_support("geo_lookup.csv"))}
        rows = _load_csv(SUPPORT_DIR / "peer_set.csv")
        assert rows, "peer_set.csv vuota"
        for row in rows:
            area = row["ref_area"]
            assert area in geo, f"peer {area} assente da geo_lookup"
            assert geo[area]["aggregato"] == "false", f"peer {area} e' un aggregato"

    def test_ogni_gruppo_ha_italia(self):
        rows = _load_csv(SUPPORT_DIR / "peer_set.csv")
        groups: dict[str, set[str]] = {}
        for row in rows:
            groups.setdefault(row["peer_group"], set()).add(row["ref_area"])
        assert "italia" in groups, "manca il gruppo 'italia'"
        assert groups["italia"] == {"ITA"}
        for name, members in groups.items():
            assert "ITA" in members, f"gruppo {name} senza Italia: confronto non ancorato"


@pytest.mark.contract
class TestComposeConfig:
    def test_dataset_e_compose(self):
        cfg = _load_yaml(COMPOSE_YML)
        assert cfg["dataset"]["source_id"] == "dataciviclab_composite"
        assert cfg["dataset"]["name"] == "oecd_confronto"
        assert "clean" not in cfg, "il compose e' mart-only: niente layer clean"

    def test_required_columns_e_chiave(self):
        cfg = _load_yaml(COMPOSE_YML)
        rules = cfg["mart"]["validate"]["table_rules"]
        assert set(rules) == set(MARTS)
        for table, rule in rules.items():
            assert rule["required_columns"] == CONTRACT_COLUMNS, table
            assert rule["primary_key"] == CONTRACT_KEY, table
        assert set(cfg["mart"]["required_tables"]) == set(MARTS)

    def test_support_e_sql_coerenti(self):
        """Ogni support dichiarato e' usato da almeno un SQL, e viceversa."""
        cfg = _load_yaml(COMPOSE_YML)
        declared = {s["name"] for s in cfg["support"]}
        used: set[str] = set()
        for sql_file in COMPOSE_SQL_DIR.glob("*.sql"):
            used |= set(
                re.findall(r"\{support\.([a-z0-9_]+)\.", sql_file.read_text(encoding="utf-8"))
            )
        assert used <= declared, f"SQL usa support non dichiarati: {sorted(used - declared)}"
        assert declared <= used, f"support dichiarati e mai usati: {sorted(declared - used)}"

    def test_support_seguono_gli_anni_del_dataset(self):
        """Quando il run passa al 2027, i support non devono restare al 2026."""
        cfg = _load_yaml(COMPOSE_YML)
        years = cfg["dataset"]["years"]
        for entry in cfg["support"]:
            if entry["type"] != "dataset":
                continue
            assert entry["years"] == years, (
                f"support {entry['name']}: years {entry['years']} != dataset.years {years}"
            )

    def test_nessun_path_hardcoded(self):
        for sql_file in COMPOSE_SQL_DIR.glob("*.sql"):
            sql = sql_file.read_text(encoding="utf-8")
            assert "out/data" not in sql, f"{sql_file.name}: path cablato, usare {{support.*}}"
            assert "'../../" not in sql, f"{sql_file.name}: path relativo cablato"


# -- Livello 2: artifact, richiede i mart locali ------------------------------


def _mart(table: str) -> pathlib.Path:
    path = _mart_path(table)
    if path is None:
        pytest.skip(f"{table} non costruito: esegui il compose")
    return path


@pytest.mark.contract
class TestMartArtifact:
    @pytest.mark.parametrize("table", list(MARTS))
    def test_schema_esatto(self, table):
        con = duckdb.connect()
        cols = [
            r[0]
            for r in con.execute(
                "DESCRIBE SELECT * FROM read_parquet(?)", [str(_mart(table))]
            ).fetchall()
        ]
        con.close()
        assert cols == CONTRACT_COLUMNS

    @pytest.mark.parametrize("table", list(MARTS))
    def test_chiave_unica(self, table):
        key = ", ".join(CONTRACT_KEY)
        ordinal = ", ".join(str(i) for i in range(1, len(CONTRACT_KEY) + 1))
        con = duckdb.connect()
        dup = con.execute(
            f"""SELECT count(*) FROM (
                    SELECT {key}, count(*) AS n
                    FROM read_parquet('{_mart(table)}')
                    GROUP BY {ordinal} HAVING count(*) > 1)"""
        ).fetchone()[0]
        con.close()
        assert dup == 0, f"{table}: {dup} chiavi duplicate ({key})"

    @pytest.mark.parametrize("table", list(MARTS))
    def test_indicatori_ammessi(self, table):
        con = duckdb.connect()
        found = {
            r[0]
            for r in con.execute(
                f"SELECT DISTINCT indicatore FROM read_parquet('{_mart(table)}')"
            ).fetchall()
        }
        con.close()
        expected = MARTS[table]["indicatori"]
        assert found == expected, f"{table}: indicatori inattesi {found ^ expected}"

    @pytest.mark.parametrize("table", list(MARTS))
    def test_livello_coerente(self, table):
        con = duckdb.connect()
        livelli = {
            r[0]
            for r in con.execute(
                f"SELECT DISTINCT livello FROM read_parquet('{_mart(table)}')"
            ).fetchall()
        }
        con.close()
        assert livelli == {MARTS[table]["livello"]}

    @pytest.mark.parametrize("table", list(MARTS))
    def test_aggregati_e_paese(self, table):
        """Nessun aggregato spacciato per paese; ogni non aggregato ha il paese."""
        con = duckdb.connect()
        bad = con.execute(
            f"""SELECT ref_area, aggregato, ref_area_paese
                FROM read_parquet('{_mart(table)}')
                WHERE (aggregato AND ref_area_paese IS NOT NULL)
                   OR (NOT aggregato AND ref_area_paese IS NULL)"""
        ).fetchall()
        con.close()
        assert not bad, f"{table}: righe con aggregato/paese incoerenti: {bad[:5]}"

    @pytest.mark.parametrize("table", list(MARTS))
    def test_lookup_copre_il_mart(self, table):
        """Ogni geografia del mart esiste nella lookup: nessun codice non mappato."""
        con = duckdb.connect()
        lookup = str(_require_support(MARTS[table]["lookup"]))
        missing = con.execute(
            f"""SELECT DISTINCT m.ref_area FROM read_parquet('{_mart(table)}') m
                LEFT JOIN read_csv('{lookup}') g USING (ref_area)
                WHERE g.ref_area IS NULL"""
        ).fetchall()
        con.close()
        assert not missing, (
            f"{table}: ref_area assenti dalla lookup: {[r[0] for r in missing][:10]}"
        )

    @pytest.mark.parametrize("table", list(MARTS))
    def test_valori_e_anni_validi(self, table):
        con = duckdb.connect()
        row = con.execute(
            f"""SELECT count(*) FILTER (WHERE valore IS NULL),
                       count(*) FILTER (WHERE anno < 1900 OR anno > 2100)
                FROM read_parquet('{_mart(table)}')"""
        ).fetchone()
        con.close()
        assert row[0] == 0, f"{table}: valori NULL"
        assert row[1] == 0, f"{table}: anni fuori range"
