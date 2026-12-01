"""Smoke test delle pagine Streamlit con `AppTest`.

Esegue ogni pagina sui mart locali e fallisce se una solleva un'eccezione o
mostra il proprio messaggio di errore. Salta quando `streamlit` non e'
installato (CI: extra `dev` senza dashboard) o quando i mart non ci sono
(checkout pulito): in locale e in pipeline e' un gate reale.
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


def _ha_dati() -> bool:
    return MART.exists() and any(MART.iterdir())


@pytest.mark.smoke
@pytest.mark.parametrize("page", PAGINE, ids=IDS)
def test_pagina_gira_senza_errori(page: pathlib.Path):
    # Import qui e non a livello di modulo: evita E402 e tiene il test
    # condizionato alla presenza di streamlit.
    from streamlit.testing.v1 import AppTest

    if not _ha_dati():
        pytest.skip("mart locali assenti: esegui `make run`")

    at = AppTest.from_file(str(page), default_timeout=120)
    at.run()

    assert not at.exception, f"{page.name}: {[str(e.value) for e in at.exception]}"
    assert not at.error, f"{page.name}: {[str(e.value) for e in at.error]}"
    # Le pagine catturano le eccezioni e mostrano "Errore: ...": senza questo
    # controllo il test sarebbe verde anche con una query rotta.
    errori = [str(w.value) for w in at.warning if str(w.value).startswith("Errore:")]
    assert not errori, f"{page.name}: {errori}"
