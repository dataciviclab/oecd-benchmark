"""
Fisco — Entrate fiscali e cuneo fiscale Italia vs G7.
"""

import sys
from pathlib import Path

import altair as alt
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))
from sources import load_mart, peer_codes

st.title("🏛️ Fisco")
st.markdown("Entrate fiscali e struttura del cuneo fiscale italiano.")

tab1, tab2 = st.tabs(["Entrate Fiscali", "Cuneo Fiscale"])

# --- TAB 1: Entrate Fiscali ---
with tab1:
    st.markdown("### Entrate fiscali Italia — Evoluzione (% PIL)")

    try:
        df = load_mart("tax_revenue", "mart_italia")

        # Entrate totali (S13 = General government, T_SPLIT = totale)
        total = df[["anno", "valore"]].sort_values("anno")

        chart = alt.Chart(total).mark_line(point=True).encode(
            x=alt.X("anno:Q", title="Anno"),
            y=alt.Y("valore:Q", title="% PIL"),
            tooltip=["anno", "valore"]
        ).properties(height=350)

        st.altair_chart(chart, width="stretch")

        # KPI
        col1, col2 = st.columns(2)
        if len(total) > 0:
            latest = total[total["anno"] == total["anno"].max()]
            prev = total[total["anno"] == total["anno"].max() - 1]
            if len(latest) > 0 and len(prev) > 0:
                val = latest["valore"].values[0]
                prev_val = prev["valore"].values[0]
                delta = val - prev_val
                col1.metric(f"Entrate {int(latest['anno'].values[0])}", f"{val:.1f}% PIL", f"{delta:+.1f} pp")
            # Crescita: ultimo anno vs 10 anni fa
            if len(total) > 2:
                max_year = total["anno"].max()
                recent = total[total["anno"] == max_year]
                old = total[total["anno"] == max_year - 10]
                if len(recent) > 0 and len(old) > 0:
                    val_r = recent["valore"].values[0]
                    val_o = old["valore"].values[0]
                    delta10 = val_r - val_o
                    col2.metric("Variazione 10 anni", f"{delta10:+.1f} pp")
    except Exception as e:
        st.warning(f"Errore: {e}")

    st.markdown("---")

    st.markdown("### Benchmark OCSE — Entrate fiscali (% PIL)")

    try:
        bm = load_mart("tax_revenue", "mart_benchmark")
        latest_year = bm["anno"].max()
        latest = bm[bm["anno"] == latest_year].sort_values("valore", ascending=False)

        country_names = {
            "ITA": "Italia", "DEU": "Germania", "FRA": "Francia",
            "GBR": "UK", "USA": "USA", "JPN": "Giappone", "CAN": "Canada",
            "DNK": "Danimarca", "BEL": "Belgio", "AUT": "Austria",
            "NOR": "Norvegia", "SWE": "Svezia", "FIN": "Finlandia",
            "NLD": "Paesi Bassi", "ESP": "Spagna", "PRT": "Portogallo",
            "GRC": "Grecia", "IRL": "Irlanda", "LUX": "Lussemburgo",
            "CHE": "Svizzera", "ISL": "Islanda", "AUS": "Australia",
            "NZL": "Nuova Zelanda", "KOR": "Corea del Sud",
            "OECD_REP": "Media OCSE"
        }
        latest["paese_en"] = latest["paese"]
        latest["paese"] = latest["ref_area"].map(country_names).fillna(latest["paese"])

        chart = alt.Chart(latest).mark_bar().encode(
            x=alt.X("valore:Q", title="% PIL"),
            y=alt.Y("paese:N", title="Paese", sort="-x"),
            color=alt.condition(
                alt.datum.ref_area == "ITA",
                alt.value("#e63946"),
                alt.value("#457b9d")
            ),
            tooltip=["paese", "paese_en", "anno", "valore"]
        ).properties(height=500)

        st.altair_chart(chart, width="stretch")

        # KPI Italia
        ita = latest[latest["ref_area"] == "ITA"]
        oecd = latest[latest["ref_area"] == "OECD_REP"]
        if len(ita) > 0:
            col1, col2 = st.columns(2)
            col1.metric("Italia", f"{ita['valore'].values[0]:.1f}% PIL")
            if len(oecd) > 0:
                delta = ita["valore"].values[0] - oecd["valore"].values[0]
                col2.metric("vs Media OCSE", f"{delta:+.1f} pp")
    except Exception as e:
        st.warning(f"Errore benchmark: {e}")

# --- TAB 2: Cuneo Fiscale ---
with tab2:
    st.markdown("### Cuneo fiscale — Confronto G7")

    try:
        df_wages = load_mart("taxing_wages", "mart_benchmark")
        # Paniere dal contratto (peer_set.csv), non cablato nella pagina.
        g7_codes = peer_codes("g7")
        g7_names = {
            "ITA": "Italia", "DEU": "Germania", "FRA": "Francia",
            "GBR": "UK", "USA": "USA", "JPN": "Giappone", "CAN": "Canada"
        }

        g7 = df_wages[df_wages["ref_area"].isin(g7_codes)].copy()
        g7["paese"] = g7["ref_area"].map(g7_names).fillna(g7["ref_area"])

        # Seleziona indicatori chiave
        indicators = g7["misura"].unique()
        selected = st.selectbox("Seleziona indicatore", options=indicators[:10])

        if selected:
            data = g7[g7["misura"] == selected]
            latest = data.sort_values("anno", ascending=False).drop_duplicates("ref_area")

            chart3 = alt.Chart(latest).mark_bar().encode(
                x=alt.X("valore:Q", title="Valore"),
                y=alt.Y("paese:N", title="Paese", sort="-x"),
                color=alt.condition(
                    alt.datum.ref_area == "ITA",
                    alt.value("#e63946"),
                    alt.value("#457b9d")
                ),
                tooltip=["paese", "anno", "valore"]
            ).properties(height=300)

            st.altair_chart(chart3, width="stretch")
    except Exception as e:
        st.warning(f"Errore: {e}")

    st.markdown("---")

    st.markdown("### Evoluzione cuneo fiscale Italia vs G7")

    try:
        # Trend per paese
        trend_countries = st.multiselect(
            "Paesi da confrontare",
            options=g7_codes,
            default=["ITA", "DEU", "FRA", "GBR"],
            key="tax_trend"
        )

        if trend_countries:
            # Prendi il primo indicatore disponibile per il trend
            trend_data = g7[
                (g7["ref_area"].isin(trend_countries)) &
                (g7["misura"] == selected)
            ].copy()
            trend_data["anno"] = trend_data["anno"].astype(int)

            chart4 = alt.Chart(trend_data).mark_line(point=True).encode(
                x=alt.X("anno:Q", title="Anno"),
                y=alt.Y("valore:Q", title="Valore"),
                color=alt.Color("paese:N", title="Paese"),
                tooltip=["anno", "paese", "valore"]
            ).properties(height=350)

            st.altair_chart(chart4, width="stretch")
    except Exception as e:
        st.warning(f"Errore: {e}")

st.caption("Fonte: OECD CTP.TPS · Tax Revenue + Taxing Wages")
