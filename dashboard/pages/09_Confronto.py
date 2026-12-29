"""Confronto internazionale — superficie OECD a tre grain.

Legge `oecd_confronto` (paese / regione / città) invece dei mart per-dataset:
un solo schema, aggregati espliciti, peer set dichiarato in `peer_set.csv`.
"""

import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))
from sources import load_mart, peer_codes

st.title("🌍 Confronto internazionale")
st.markdown(
    "Un indicatore alla volta, tutti i paesi della fonte: Italia contro il "
    "paniere dichiarato nel [contratto](https://github.com/dataciviclab/oecd-benchmark/"
    "blob/main/docs/BENCHMARK_CONTRACT.md)."
)

GRAINS = {
    "Paesi": ("mart_confronto_paese", "country"),
    "Regioni (TL2)": ("mart_confronto_regione", "region"),
    "Città (FUA)": ("mart_confronto_citta", "city"),
}
PEER_GROUPS = {"core_eu": "Core EU (ITA, DEU, FRA, ESP)", "g7": "G7", "italia": "Italia (paesi)"}

# Misura da mostrare come default quando un indicatore ne ha piu' di una:
# e' una scelta di visualizzazione, non di dato (il mart tiene tutto).
MISURA_PREDEFINITA = {"cuneo_fiscale": "AV_TW"}


@st.cache_data(ttl=300, show_spinner=False)
def _load(table: str) -> pd.DataFrame:
    df = load_mart("confronto", table)
    df["mult"] = pd.to_numeric(df["unit_mult"], errors="coerce").fillna(0).astype(int)
    df["valore_scalato"] = df["valore"] * (10 ** df["mult"])
    return df


def _ultimo_anno(df: pd.DataFrame) -> int:
    return int(df["anno"].max())


def _unita_predefinita(df: pd.DataFrame) -> str:
    """L'unita' con piu' righe nell'ultimo anno: evita default vuoti."""
    anno = _ultimo_anno(df)
    recente = df[df["anno"] == anno]
    return str(recente["unita"].value_counts().index[0])


col1, col2, col3 = st.columns([1, 1, 1])
with col1:
    grain_label = st.selectbox("Grain", list(GRAINS), index=0)
with col2:
    gruppo = st.selectbox("Paniere", list(PEER_GROUPS), index=0, format_func=PEER_GROUPS.get)
with col3:
    mostra_aggregati = st.checkbox("Includi aggregati (media OCSE, UE, …)", value=True)

table, livello = GRAINS[grain_label]

try:
    dati = _load(table)
except Exception as e:  # pragma: no cover - dipende da GCS/out locale
    st.error(f"Impossibile caricare il compose ({table}): {e}")
    st.stop()

# --- Indicatore, dettaglio, unita' -----------------------------------------
indicatori = (
    dati[["indicatore", "indicatore_label"]]
    .drop_duplicates()
    .sort_values("indicatore_label")
)
c1, c2, c3, c4 = st.columns(4)
with c1:
    indicatore = st.selectbox(
        "Indicatore",
        indicatori["indicatore"].tolist(),
        format_func=lambda x: indicatori.set_index("indicatore")["indicatore_label"].get(x, x),
    )

sel = dati[dati["indicatore"] == indicatore]
dettaglio = None
if sel["dettaglio"].notna().any():
    dettagli = sel[["dettaglio", "dettaglio_label"]].dropna(subset=["dettaglio"]).drop_duplicates()
    det_map = {
        code: (label if isinstance(label, str) and label else code)
        for code, label in zip(dettagli["dettaglio"], dettagli["dettaglio_label"])
    }
    with c2:
        dettaglio = st.selectbox(
            "Dettaglio", sorted(det_map), format_func=lambda x: det_map.get(x, x)
        )
    sel = sel[sel["dettaglio"] == dettaglio]

# La misura e' una dimensione reale della fonte (il cuneo fiscale ne ha 13):
# senza selettore si sovrappongono piu' serie sullo stesso anno.
misure = sel[["misura", "misura_label"]].dropna(subset=["misura"]).drop_duplicates()
misura = None
if len(misure) > 1:
    mis_map = {
        code: (label if isinstance(label, str) and label else code)
        for code, label in zip(misure["misura"], misure["misura_label"])
    }
    ordinate = sorted(mis_map)
    preferita = MISURA_PREDEFINITA.get(indicatore)
    indice = ordinate.index(preferita) if preferita in ordinate else 0
    with c3:
        misura = st.selectbox("Misura", ordinate, index=indice, format_func=lambda x: mis_map.get(x, x))
elif len(misure) == 1:
    misura = misure.iloc[0]["misura"]
if misura is not None:
    sel = sel[sel["misura"] == misura]

unita_disponibili = sorted(sel["unita"].dropna().unique().tolist())
with c4:
    unita = st.selectbox("Unita'", unita_disponibili, index=unita_disponibili.index(_unita_predefinita(sel)))
sel = sel[sel["unita"] == unita]

# --- Geografie -------------------------------------------------------------
if livello == "country":
    paesi = peer_codes(gruppo)
    sel = sel[sel["ref_area"].isin(paesi)]
    if mostra_aggregati:
        aggregati = dati[
            (dati["indicatore"] == indicatore) & (dati["unita"] == unita) & dati["aggregato"]
        ]
        if dettaglio is not None:
            aggregati = aggregati[aggregati["dettaglio"] == dettaglio]
        if misura is not None:
            # Senza questo filtro gli aggregati portano tutte le misure dello
            # stesso indicatore e la linea fa zigzag (bug visto sul cuneo).
            aggregati = aggregati[aggregati["misura"] == misura]
        sel = pd.concat([sel, aggregati], ignore_index=True)
else:
    paesi_disponibili = sorted(sel["ref_area_paese"].dropna().unique().tolist())
    preferiti = [p for p in peer_codes("core_eu") if p in paesi_disponibili]
    scelti = st.multiselect(
        "Paesi",
        paesi_disponibili,
        default=preferiti or paesi_disponibili[:4],
        help="Il grain non e' paese: si filtrano le geografie per nazione.",
    )
    sel = sel[sel["ref_area_paese"].isin(scelti)]
    if not mostra_aggregati:
        sel = sel[~sel["aggregato"]]

if sel.empty:
    st.warning("Nessun dato per questa combinazione (indicatore, unita', paniere).")
    st.stop()

# Nome leggibile: l'Italia si chiama cosi' anche se la fonte la etichetta "Italy".
sel = sel.copy()
sel["nome"] = sel["territorio"]
sel.loc[sel["ref_area"] == "ITA", "nome"] = "Italia"

# Cap delle serie per leggibilita': vale per le geografie reali. Gli aggregati
# restano sempre, anche quando il loro ultimo anno e' piu' vecchio dei paesi
# (es. un aggregato fonte puo' fermarsi a un anno precedente).
ultimo = _ultimo_anno(sel)
paesi_top = (
    sel[~sel["aggregato"] & (sel["anno"] == ultimo)]
    .groupby("nome", as_index=False)["valore_scalato"]
    .max()
    .nlargest(12, "valore_scalato")["nome"]
    .tolist()
)
sel = sel[sel["nome"].isin(paesi_top) | sel["aggregato"]]
nomi = sorted(sel["nome"].unique())
base = [
    "#457b9d", "#2a9d8f", "#e9c46a", "#f4a261", "#8d99ae", "#6a4c93",
    "#1b998b", "#c9184a", "#3d5a80", "#98c1d9", "#ee6c4d", "#293241",
]
mappa_colori = {nome: base[i % len(base)] for i, nome in enumerate(nomi)}
mappa_colori["Italia"] = "#e63946"
etichetta_unita = (
    str(sel["unita_label"].dropna().iloc[0])
    if sel["unita_label"].notna().any()
    else unita
)

# --- Serie storica ---------------------------------------------------------
st.markdown(f"### {indicatore.replace('_', ' ').title()} — {grain_label.lower()}")
chart = (
    alt.Chart(sel)
    .mark_line(point=True)
    .encode(
        x=alt.X("anno:Q", title="Anno", axis=alt.Axis(format="d")),
        y=alt.Y("valore_scalato:Q", title=etichetta_unita),
        color=alt.Color(
            "nome:N",
            title=None,
            scale=alt.Scale(domain=nomi, range=[mappa_colori[n] for n in nomi]),
        ),
        tooltip=[
            alt.Tooltip("anno:Q", title="Anno", format="d"),
            alt.Tooltip("nome:N", title="Territorio"),
            alt.Tooltip("valore_scalato:Q", title=etichetta_unita, format=",.2f"),
            alt.Tooltip("obs_status:N", title="Stato"),
        ],
    )
    .properties(height=420)
)
st.altair_chart(chart, width="stretch")

# --- Ultimo anno disponibile per serie ------------------------------------
# Non un unico anno per tutti: un aggregato puo' essere piu' vecchio dei paesi.
st.markdown(f"### Ultimo dato disponibile per serie (al più {ultimo})")
ultimi = (
    sel.sort_values("anno")
    .groupby("nome", as_index=False)
    .tail(1)[["nome", "anno", "ref_area", "valore_scalato", "unita", "obs_status"]]
    .sort_values("valore_scalato", ascending=False)
    .rename(
        columns={
            "nome": "Territorio",
            "anno": "Anno",
            "ref_area": "Codice",
            "valore_scalato": unita,
            "unita": "Unita'",
            "obs_status": "Stato",
        }
    )
)
st.dataframe(ultimi, width="stretch", hide_index=True)

st.caption(
    f"Fonte: OECD via `oecd_confronto` ({table}), snapshot 2026. "
    "`Stato`: A effettivo, E stima, P provvisorio, vuoto = non flaggato. "
    "Valori riscalati con `unit_mult`."
)
