"""Fonti dati per la dashboard OECD Benchmark."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st
from lab_connectors.duckdb.queries import load_mart_table, query_clean
from lab_connectors.registry import load_registry

_REPO = Path(__file__).parent.parent
_registry = load_registry(_REPO / "registry" / "registry.json")
PREFIX = "oecd-benchmark/"

# Peer set del contratto benchmark: policy scritta a mano, sta nel repo e quindi
# e' disponibile anche nel container della dashboard.
PEER_SET = _REPO / "compose" / "oecd-confronto" / "support" / "peer_set.csv"

DATASETS = {
    "ghg": "oecd_fua_ghg",
    "economy": "oecd_fua_economy",
    "health": "oecd_health_expenditure",
    "gdp": "oecd_regional_gdp",
    "education": "oecd_education_attainment",
    "unemployment": "oecd_unemployment",
    "tax_revenue": "oecd_tax_revenue",
    "taxing_wages": "oecd_taxing_wages",
    "share_prices": "oecd_share_prices",
    "confronto": "oecd_confronto",
}


def _slug(alias: str) -> str:
    return DATASETS.get(alias, alias)


@st.cache_data(ttl=300, show_spinner=False)
def load_mart(slug: str, table: str, year: int = 2026) -> pd.DataFrame:
    return load_mart_table(_slug(slug), table, year, prefix=PREFIX)


@st.cache_data(ttl=300, show_spinner=False)
def query(slug: str, sql: str, years: list[int] | None = None) -> pd.DataFrame:
    return query_clean(_slug(slug), sql, years or [2026], prefix=PREFIX)


@st.cache_data(ttl=3600, show_spinner=False)
def load_peer_set() -> pd.DataFrame:
    """Paniere di confronto dichiarato: colonne ref_area, peer_group, nota."""
    return pd.read_csv(PEER_SET)


@st.cache_data(ttl=3600, show_spinner=False)
def peer_codes(group: str) -> list[str]:
    df = load_peer_set()
    return sorted(df.loc[df["peer_group"] == group, "ref_area"].tolist())
