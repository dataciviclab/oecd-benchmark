#!/usr/bin/env python3
"""Genera le lookup geografiche sub-nazionali del contratto benchmark.

Produce:
  compose/oecd-confronto/support/geo_regioni.csv  (codici TL2)
  compose/oecd-confronto/support/geo_citta.csv    (codici FUA)

La fonte non espone il paese nel clean regionale/città: il paese si ricava dal
prefisso ISO2 del codice (``ITC4`` -> ``IT`` -> Italia). La mappa è esplicita e
il comando **fallisce** su un prefisso sconosciuto: meglio un errore visibile di
un codice geografico classificato a caso.

I codici che non sono una regione/città reale (aggregati come ``EU27_2020``,
``ITZZ``, ``EA19``) finiscono con ``aggregato = true`` e nota di provenienza.

Uso:
    python scripts/generate_geo_subnazionale.py
    python scripts/generate_geo_subnazionale.py --check
"""

from __future__ import annotations

import argparse
import pathlib
import sys

import duckdb

ROOT = pathlib.Path(__file__).resolve().parent.parent
SUPPORT = ROOT / "compose" / "oecd-confronto" / "support"
OUT_REGIONI = SUPPORT / "geo_regioni.csv"
OUT_CITTA = SUPPORT / "geo_citta.csv"
COUNTRY_LOOKUP = SUPPORT / "geo_lookup.csv"

SOURCES_REGIONI = ("oecd_regional_gdp", "oecd_education_attainment")
SOURCES_CITTA = ("oecd_fua_economy", "oecd_fua_ghg")

# ISO 3166-1 alpha-2 -> alpha-3. Include le eccezioni usate da NUTS/OECD:
# EL (Grecia) e UK (Regno Unito) al posto di GR e GB.
ISO2_TO_ISO3 = {
    "AT": "AUT", "AU": "AUS", "BE": "BEL", "BG": "BGR", "BR": "BRA",
    "CA": "CAN", "CH": "CHE", "CL": "CHL", "CN": "CHN", "CO": "COL",
    "CR": "CRI", "CY": "CYP", "CZ": "CZE", "DE": "DEU", "DK": "DNK",
    "EE": "EST", "EG": "EGY", "EL": "GRC", "ES": "ESP", "FI": "FIN",
    "FR": "FRA", "GB": "GBR", "GR": "GRC", "HR": "HRV", "HU": "HUN",
    "ID": "IDN", "IE": "IRL", "IL": "ISR", "IN": "IND", "IS": "ISL",
    "IT": "ITA", "JP": "JPN", "KR": "KOR", "LT": "LTU", "LU": "LUX",
    "LI": "LIE", "LV": "LVA", "MA": "MAR", "ME": "MNE", "MK": "MKD",
    "MO": "MAC", "MT": "MLT", "MX": "MEX",
    "NL": "NLD", "NO": "NOR", "NZ": "NZL", "PE": "PER", "PL": "POL",
    "PT": "PRT", "RO": "ROU", "RS": "SRB", "RU": "RUS", "SA": "SAU",
    "SE": "SWE", "SI": "SVN", "SK": "SVK", "TN": "TUN", "TR": "TUR",
    "UK": "GBR", "US": "USA", "ZA": "ZAF",
}


def _clean_parquet(dataset: str) -> pathlib.Path:
    matches = sorted((ROOT / "out" / "data" / "clean" / dataset).glob("*/*_clean.parquet"))
    if not matches:
        raise SystemExit(
            f"clean non trovato per {dataset}: esegui prima `make run` "
            f"(atteso out/data/clean/{dataset}/<anno>/)"
        )
    return matches[-1]


def _distinct_codes(
    datasets: tuple[str, ...], code_col: str, label_col: str
) -> dict[str, str]:
    """codice -> label della fonte (regione o città)."""
    con = duckdb.connect()
    seen: dict[str, str] = {}
    for dataset in datasets:
        path = _clean_parquet(dataset)
        rows = con.execute(
            f"SELECT DISTINCT {code_col}, {label_col} FROM read_parquet(?) ORDER BY 1",
            [str(path)],
        ).fetchall()
        for code, label in rows:
            if code:
                seen.setdefault(code, label or "")
    con.close()
    return seen


def _country_codes() -> set[str]:
    con = duckdb.connect()
    rows = con.execute(
        "SELECT ref_area FROM read_csv(?) WHERE aggregato = false", [str(COUNTRY_LOOKUP)]
    ).fetchall()
    con.close()
    return {r[0] for r in rows}


# Prefissi che nella fonte sono aggregazioni sovra-nazionali, non paesi.
# Tutto ciò che non è qui e non ha un paese noto è un errore: meglio fermarsi
# che classificare a caso (la regola è promessa da BENCHMARK_CONTRACT.md).
AGGREGATE_PREFIXES = {"EU", "EA", "OE"}


def _classify(code: str, *, is_city: bool) -> tuple[bool | None, str | None, str]:
    """Ritorna (aggregato, ref_area_paese, nota).

    ``aggregato is None`` significa "prefisso sconosciuto": il chiamante deve
    interrompere la generazione, non indovinare.
    """
    iso3_set = set(ISO2_TO_ISO3.values())

    if is_city:
        # I codici FUA finiscono con C/F e hanno prefisso ISO2 (IT001F) o ISO3
        # (KOR01F, USA100C).
        if code[-1:] in ("C", "F") and code[:3] in iso3_set:
            return False, code[:3], ""
        if code[-1:] in ("C", "F") and code[:2] in ISO2_TO_ISO3:
            return False, ISO2_TO_ISO3[code[:2]], ""
        return None, None, "codice FUA con prefisso non riconosciuto"

    # Regioni: NUTS 1/2/3 (3-5 caratteri). Sono aggregati i totali nazionali
    # (codice ISO3 di 3 lettere o ISO2 di 2), i codici "extra-regio"/totali NUTS
    # (*ZZ, *ZZZ) e le aggregazioni UE/EA.
    if len(code) == 3 and code in iso3_set:
        return True, None, "totale nazionale (codice ISO3)"
    if len(code) <= 2:
        return True, None, "totale nazionale o aggregazione"
    if code.endswith(("ZZ", "ZZZ")):
        return True, None, "codice NUTS extra-regio o totale"
    if code[:2] not in ISO2_TO_ISO3:
        if code[:2] in AGGREGATE_PREFIXES:
            return True, None, "aggregazione sovra-nazionale"
        return None, None, "prefisso senza paese noto"
    return False, ISO2_TO_ISO3[code[:2]], ""


def _build(codes: dict[str, str], *, is_city: bool, valid_countries: set[str]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    unknown: list[str] = []
    fuori_copertura: set[str] = set()
    for code in sorted(codes):
        aggregato, ref_area_paese, nota = _classify(code, is_city=is_city)
        if aggregato is None:
            unknown.append(f"{code} (prefisso {code[:2]})")
            continue
        if ref_area_paese and ref_area_paese not in valid_countries:
            # Paese reale ma senza dataset a livello paese (es. Tunisia): la
            # geografia resta valida, il join al grain paese non esiste.
            fuori_copertura.add(ref_area_paese)
            nota = "paese non coperto dai dataset a livello paese"
        rows.append(
            {
                "ref_area": code,
                "livello": "city" if is_city else ("aggregate" if aggregato else "region"),
                "aggregato": "true" if aggregato else "false",
                "ref_area_paese": ref_area_paese or "",
                "nota": nota,
            }
        )
    if unknown:
        raise SystemExit(
            "prefissi senza paese noto (aggiungi il paese a ISO2_TO_ISO3 o il "
            "prefisso ad AGGREGATE_PREFIXES): " + ", ".join(unknown[:20])
        )
    if fuori_copertura:
        print(
            "  paesi senza dataset paese (ref_area_paese non joina): "
            + ", ".join(sorted(fuori_copertura))
        )
    return rows


def _render(rows: list[dict[str, str]]) -> str:
    header = ["ref_area", "livello", "aggregato", "ref_area_paese", "nota"]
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

    valid = _country_codes()
    outputs = {
        OUT_REGIONI: _build(
            _distinct_codes(SOURCES_REGIONI, "ref_area", "paese"),
            is_city=False,
            valid_countries=valid,
        ),
        OUT_CITTA: _build(
            _distinct_codes(SOURCES_CITTA, "fua_code", "citta"),
            is_city=True,
            valid_countries=valid,
        ),
    }

    failed = False
    for path, rows in outputs.items():
        text = _render(rows)
        if args.check:
            current = path.read_text(encoding="utf-8") if path.exists() else ""
            if current != text:
                print(f"{path} non aggiornato", file=sys.stderr)
                failed = True
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        n_agg = sum(1 for r in rows if r["aggregato"] == "true")
        print(f"scritto {path} ({len(rows)} codici, {n_agg} aggregati)")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
