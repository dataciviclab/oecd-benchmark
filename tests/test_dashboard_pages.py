"""Test delle pagine Streamlit con `AppTest`.

Esegue ogni pagina sui mart locali e fallisce se una solleva un'eccezione o
mostra il proprio messaggio di errore.

**Gate locale, non in CI**: su una PR il job installa `.[dev]` (senza
`streamlit`) e non ha i mart nel checkout, quindi il modulo si salta. Gira
dove i dati ci sono (`make run` in locale, pipeline con `out/` popolato).

Due test di regressione coprono i difetti visti in review:
  • il selettore `misura` — senza, il cuneo fiscale sovrappone 13 serie;
  • gli aggregati con ultimo anno più vecchio dei paesi (es. entrate fiscali).
"""

from __future__ import annotations

import pathlib

import pytest

pytest.importorskip("streamlit")

ROOT = pathlib.Path(__file__).resolve().parent.parent
DASH = ROOT / "dashboard"
MART = ROOT / "out" / "data" / "mart"
PAGINE = sorted([*(DASH / "pages").glob("*.py"), DASH / "app.py"])
IDS = [p.name for p in PAGINE]
CONFRONTO = DASH / "pages" / "09_Confronto.py"


def _ha_dati() -> bool:
    return MART.exists() and any(MART.iterdir())


def _app(page: pathlib.Path):
    # Import qui e non a livello di modulo: evita E402 e tiene il test
    # condizionato alla presenza di streamlit.
    from streamlit.testing.v1 import AppTest

    if not _ha_dati():
        pytest.skip("mart locali assenti: esegui `make run`")

    at = AppTest.from_file(str(page), default_timeout=120)
    at.run()
    return at


@pytest.mark.policy
@pytest.mark.parametrize("page", PAGINE, ids=IDS)
def test_pagina_gira_senza_errori(page: pathlib.Path):
    at = _app(page)

    assert not at.exception, f"{page.name}: {[str(e.value) for e in at.exception]}"
    assert not at.error, f"{page.name}: {[str(e.value) for e in at.error]}"
    # Le pagine catturano le eccezioni e mostrano "Errore: ...": senza questo
    # controllo il test sarebbe verde anche con una query rotta.
    errori = [str(w.value) for w in at.warning if str(w.value).startswith("Errore:")]
    assert not errori, f"{page.name}: {errori}"


@pytest.mark.policy
def test_confronto_ha_il_selettore_misura():
    """Senza `misura`, il cuneo fiscale sovrappone 13 serie sullo stesso anno."""
    at = _app(CONFRONTO)
    etichette = [s.label for s in at.selectbox]
    assert "Misura" in etichette
    misura = at.selectbox[etichette.index("Misura")]
    assert misura.value == "AV_TW", "default atteso: average tax wedge"


@pytest.mark.policy
def test_confronto_mostra_aggregati_con_anno_vecchio(monkeypatch):
    """L'aggregato resta in tabella anche se il suo ultimo anno è più vecchio.

    Fixture sintetica: dal 2026-12-29 i dati OECD non hanno più un aggregato
    più vecchio dei paesi, ma la pagina deve continuare a gestire il caso.
    """
    import sys

    import pandas as pd

    sys.path.insert(0, str(DASH))
    import sources
    from streamlit.testing.v1 import AppTest

    cols = [
        "anno", "ref_area", "livello", "ref_area_paese", "territorio",
        "indicatore", "indicatore_label", "dettaglio", "dettaglio_label",
        "misura", "misura_label", "unita", "unita_label", "unit_mult",
        "valore", "obs_status", "aggregato", "fonte_dataset",
    ]
    rows = []
    for code, name in [("ITA", "Italy"), ("DEU", "Germany"), ("FRA", "France"), ("ESP", "Spain")]:
        for anno, valore in [(2022, 42.0), (2021, 41.0)]:
            rows.append({
                "anno": anno, "ref_area": code, "livello": "country",
                "ref_area_paese": None, "territorio": name,
                "indicatore": "entrate_fiscali",
                "indicatore_label": "Entrate fiscali totali",
                "dettaglio": None, "dettaglio_label": None,
                "misura": "TAX_REV", "misura_label": "Tax revenue",
                "unita": "PT_B1GQ", "unita_label": "% PIL", "unit_mult": 0,
                "valore": valore, "obs_status": "A", "aggregato": False,
                "fonte_dataset": "oecd_tax_revenue",
            })
    rows.append({
        "anno": 2021, "ref_area": "OECD_REP", "livello": "country",
        "ref_area_paese": None, "territorio": "OECD average country",
        "indicatore": "entrate_fiscali",
        "indicatore_label": "Entrate fiscali totali",
        "dettaglio": None, "dettaglio_label": None,
        "misura": "TAX_REV", "misura_label": "Tax revenue",
        "unita": "PT_B1GQ", "unita_label": "% PIL", "unit_mult": 0,
        "valore": 35.0, "obs_status": "A", "aggregato": True,
        "fonte_dataset": "oecd_tax_revenue",
    })
    fake = pd.DataFrame(rows, columns=cols)
    monkeypatch.setattr(sources, "load_mart", lambda slug, table: fake)
    monkeypatch.setattr(sources, "peer_codes", lambda group: ["ITA", "DEU", "FRA", "ESP"])

    import streamlit as st

    st.cache_data.clear()
    at = AppTest.from_file(str(CONFRONTO), default_timeout=120)
    at.run()
    assert not at.exception

    df = at.dataframe[0].value
    territori = set(df["Territorio"])
    assert "OECD average country" in territori, f"aggregato assente: {territori}"
    anno_aggregato = df.loc[df["Territorio"] == "OECD average country", "Anno"].iloc[0]
    anno_paesi = df.loc[df["Territorio"] != "OECD average country", "Anno"].max()
    assert anno_aggregato < anno_paesi, "il caso da proteggere è un aggregato più vecchio"
