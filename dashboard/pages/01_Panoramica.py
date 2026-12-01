"""
Panoramica — Visione d'insieme dei dati OECD.
"""

import sys
from pathlib import Path

import altair as alt
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))
from lab_connectors.formatters import fmt_num, fmt_pct

from sources import load_mart, query

st.title("🌍 OECD Data Explorer")
st.markdown("**Benchmark internazionale**: emissioni, PIL, salute, istruzione — dati OCSE per l'Italia.")

# --- KPI Cards ---
st.markdown("### Indicatori chiave (2022)")

col1, col2, col3, col4 = st.columns(4)

def _ultimo(serie):
    """Ultimo anno disponibile e valore (o None): niente anni cablati."""
    if serie is None or serie.empty:
        return None, None
    anno = int(serie["anno"].max())
    return anno, serie.loc[serie["anno"] == anno, "valore"].iloc[0]


# Emissioni Roma
try:
    anno, val = _ultimo(load_mart("ghg", "mart_benchmark").query("citta == 'Roma'"))
    col1.metric(f"🏭 Roma {anno}", f"{fmt_num(val)} Mt", "Mt CO2e")
except Exception:
    col1.metric("🏭 Roma", "N/D")

# Milano: produttività per occupato (misura LAB_PROD), non PIL pro capite.
try:
    anno, val = _ultimo(
        load_mart("economy", "mart_italia").query("citta == 'Milano' and misura == 'LAB_PROD'")
    )
    col2.metric(f"💰 Milano {anno}", f"${fmt_num(val)}", "Produttività per occupato")
except Exception:
    col2.metric("💰 Milano", "N/D")

# Spesa sanitaria
try:
    anno, val = _ultimo(
        load_mart("health", "mart_italia").query("unita == 'PT_B1GQ' and function_code == '_T'")
    )
    col3.metric(f"🏥 Italia {anno}", fmt_pct(val), "Spesa sanitaria % PIL")
    if anno >= 2025:
        col3.caption("dato provvisorio nella fonte (P)")
except Exception:
    col3.metric("🏥 Italia", "N/D")

# Istruzione: riga nazionale (CTRY) dal clean, non media delle regioni.
try:
    df_edu = query(
        "education",
        """
        SELECT anno, valore FROM clean_input
        WHERE ref_area = 'ITA' AND livello_territoriale = 'CTRY'
          AND educazione = 'ISCED11_5T8' AND eta = 'Y25T64' AND sesso = '_T'
        """,
    )
    anno = int(df_edu["anno"].max())
    val = float(df_edu.loc[df_edu["anno"] == anno, "valore"].iloc[0])
    col4.metric(f"🎓 Italia {anno}", fmt_pct(val), "Istruzione terziaria")
except Exception:
    col4.metric("🎓 Italia", "N/D")

st.markdown("---")

# --- Trend emissioni 30 anni ---
st.markdown("### Trend emissioni GHG (1990-2024)")

try:
    df_trend = load_mart("ghg", "mart_italia")
    cities = ["Roma", "Milano", "Torino", "Napoli"]
    trend_data = df_trend[
        (df_trend["citta"].isin(cities)) &
        (df_trend["unita"] == "T_CO2E") &
        (df_trend["pollutante"] == "GHG_TOTAL")
    ][["anno", "citta", "valore"]]

    chart = alt.Chart(trend_data).mark_line(point=True).encode(
        x=alt.X("anno:Q", title="Anno"),
        y=alt.Y("valore:Q", title="Mt CO2e"),
        color=alt.Color("citta:N", title="Città"),
        tooltip=["anno", "citta", "valore"]
    ).properties(height=350)

    st.altair_chart(chart, width="stretch")
except Exception as e:
    st.warning(f"Errore nel caricamento trend: {e}")

# --- Confronto emissioni con Europa ---
st.markdown("### Emissioni GHG — Confronto città europee (2022)")

try:
    df_bench = load_mart("ghg", "mart_benchmark")
    europe = df_bench[
        (df_bench["anno"] == 2022) &
        (df_bench["unita"] == "T_CO2E") &
        (df_bench["pollutante"] == "GHG_TOTAL") &
        (df_bench["fua_code"].isin([
            "IT001F", "IT002F", "IT004F",  # Roma, Milano, Torino
            "UK001F", "FR001F", "DE001F",  # London, Paris, Berlin
            "ES001F", "ES002F"             # Madrid, Barcelona
        ]))
    ][["citta", "valore"]].sort_values("valore", ascending=True)

    europe["gruppo"] = europe["citta"].apply(lambda x: "Italia" if x in ["Roma", "Milano", "Torino"] else "OCSE")

    chart2 = alt.Chart(europe).mark_bar().encode(
        x=alt.X("valore:Q", title="Mt CO2e"),
        y=alt.Y("citta:N", title="Città", sort="-x"),
        color=alt.Color("gruppo:N", title="Gruppo", scale=alt.Scale(domain=["Italia", "OCSE"], range=["#e63946", "#457b9d"])),
        tooltip=["citta", "valore"]
    ).properties(height=300)

    st.altair_chart(chart2, width="stretch")
except Exception as e:
    st.warning(f"Errore nel caricamento benchmark: {e}")

# --- Note ---
st.markdown("---")
st.caption("""
**Fonte**: OECD Data Explorer (SDMX API) · Dati: 1990-2024 · Aggiornato: 2026-09-27
""")
