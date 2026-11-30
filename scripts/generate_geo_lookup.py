#!/usr/bin/env python3
"""Genera la lookup geografica del contratto benchmark OECD.

Legge i clean pubblicati dei dataset comparator e scrive
``compose/oecd-confronto/support/geo_lookup.csv`` con una riga per
``ref_area`` vista nei dati.

Regola: un codice ISO3 alpha-3 è un paese; tutto il resto è un aggregato
dichiarato dalla fonte. Gli aggregati NON vengono unificati tra flow
diversi (es. ``OECD_REP`` = "OECD average country" e ``OECD`` = "OECD"
non sono dimostrabilmente la stessa cosa), quindi il codice resta quello
della fonte e cambia solo il flag ``aggregato``.

Uso:
    python scripts/generate_geo_lookup.py
    python scripts/generate_geo_lookup.py --check   # exit 1 se da rigenerare
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

import duckdb

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "compose" / "oecd-confronto" / "support" / "geo_lookup.csv"

# Dataset comparator a grano paese che alimentano mart_confronto_paese.
SOURCE_DATASETS = (
    "oecd_tax_revenue",
    "oecd_taxing_wages",
    "oecd_unemployment",
    "oecd_health_expenditure",
    "oecd_share_prices",
    "oecd_air_emissions",
    "oecd_forest",
    "oecd_green_transition",
)

ISO3 = re.compile(r"^[A-Z]{3}$")


def _clean_parquet(dataset: str) -> pathlib.Path:
    matches = sorted((ROOT / "out" / "data" / "clean" / dataset).glob("*/*_clean.parquet"))
    if not matches:
        raise SystemExit(
            f"clean non trovato per {dataset}: esegui prima `make run` "
            f"(atteso out/data/clean/{dataset}/<anno>/)"
        )
    return matches[-1]


def collect() -> dict[str, dict[str, str]]:
    con = duckdb.connect()
    seen: dict[str, dict[str, str]] = {}
    for dataset in SOURCE_DATASETS:
        path = _clean_parquet(dataset)
        rows = con.execute(
            "SELECT DISTINCT ref_area, paese FROM read_parquet(?) ORDER BY 1", [str(path)]
        ).fetchall()
        for ref_area, paese in rows:
            if not ref_area:
                continue
            known = seen.get(ref_area)
            # La label può variare tra flow: teniamo la prima non vuota.
            if known is None or (not known["paese"] and paese):
                seen[ref_area] = {"paese": paese or "", "dataset": dataset}
    con.close()
    return seen


def build_rows(seen: dict[str, dict[str, str]]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for ref_area in sorted(seen):
        info = seen[ref_area]
        is_country = bool(ISO3.match(ref_area))
        nota = ""
        if not is_country:
            nota = (
                f"aggregato dichiarato dalla fonte in {info['dataset']}: "
                f"{info['paese'] or 'label assente'}"
            )
        rows.append(
            {
                "ref_area": ref_area,
                "livello": "country" if is_country else "aggregate",
                "aggregato": "false" if is_country else "true",
                "paese": info["paese"],
                "nota": nota,
            }
        )
    return rows


def render(rows: list[dict[str, str]]) -> str:
    header = ["ref_area", "livello", "aggregato", "paese", "nota"]
    lines = [",".join(header)]
    for row in rows:
        cells = []
        for key in header:
            value = row[key]
            if any(ch in value for ch in (",", '"', "\n")):
                value = '"' + value.replace('"', '""') + '"'
            cells.append(value)
        lines.append(",".join(cells))
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="verifica senza scrivere")
    args = parser.parse_args()

    text = render(build_rows(collect()))

    if args.check:
        current = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        if current != text:
            print(f"{OUT} non aggiornato: esegui scripts/generate_geo_lookup.py", file=sys.stderr)
            return 1
        print(f"{OUT} aggiornato")
        return 0

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(f"scritto {OUT} ({len(text.splitlines()) - 1} righe)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
