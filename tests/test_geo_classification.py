"""Regole di classificazione geografica del compose benchmark.

Protegge il guardrail dichiarato in `BENCHMARK_CONTRACT.md`: un prefisso senza
paese noto **blocca** la generazione, non diventa un aggregato. Senza test, il
`raise` torna codice morto alla prima rifattorizzazione.
"""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import generate_geo_subnazionale as geo  # noqa: E402


class TestClassify:
    def test_regione_con_paese_noto(self):
        assert geo._classify("ITC4", is_city=False) == (False, "ITA", "")

    def test_regione_iso3_e_totale(self):
        aggregato, paese, _ = geo._classify("MAR", is_city=False)
        assert (aggregato, paese) == (True, None)

    def test_aggregato_sovranazionale(self):
        aggregato, paese, _ = geo._classify("EU27_2020", is_city=False)
        assert (aggregato, paese) == (True, None)

    def test_prefisso_ignoto_non_e_un_aggregato(self):
        """Il caso che il contratto promette di bloccare."""
        aggregato, _, _ = geo._classify("QQ99", is_city=False)
        assert aggregato is None

    def test_citta_con_paese_noto(self):
        assert geo._classify("IT001F", is_city=True)[:2] == (False, "ITA")
        assert geo._classify("USA100C", is_city=True)[:2] == (False, "USA")

    def test_citta_prefisso_ignoto(self):
        assert geo._classify("QQ001F", is_city=True)[0] is None
