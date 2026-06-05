"""Tests for CostaRicaBCRParser."""

import pytest
from pathlib import Path

from app.services.parsers import CostaRicaBCRParser, RawTransaction


@pytest.fixture
def parser() -> CostaRicaBCRParser:
    return CostaRicaBCRParser()


@pytest.fixture
def sample_csv(tmp_path: Path, sample_bcr_content: str) -> Path:
    csv_file = tmp_path / "statement.csv"
    csv_file.write_text(sample_bcr_content, encoding="utf-8")
    return csv_file


def test_can_parse_bcr_content(parser, sample_bcr_content):
    assert parser.can_parse(sample_bcr_content)


def test_can_parse_rejects_unrelated_content(parser):
    assert not parser.can_parse("Name,Amount\nAlice,100")


def test_parse_file_returns_three_transactions(parser, sample_csv):
    transactions = parser.parse_file(sample_csv)
    assert len(transactions) == 3


def test_first_transaction_fields(parser, sample_csv):
    tx = parser.parse_file(sample_csv)[0]
    assert tx.fecha == "02/01/2025"
    assert tx.tipo == "debito"
    assert tx.monto == pytest.approx(250.00)


def test_credit_transaction_detected(parser, sample_csv):
    transactions = parser.parse_file(sample_csv)
    credit_txs = [t for t in transactions if t.tipo == "credito"]
    assert len(credit_txs) == 1
    assert credit_txs[0].monto == pytest.approx(1111.43)


def test_debit_transactions_detected(parser, sample_csv):
    transactions = parser.parse_file(sample_csv)
    debit_txs = [t for t in transactions if t.tipo == "debito"]
    assert len(debit_txs) == 2


def test_transactions_have_nonempty_fecha(parser, sample_csv):
    for tx in parser.parse_file(sample_csv):
        assert tx.fecha


def test_transactions_have_positive_monto(parser, sample_csv):
    for tx in parser.parse_file(sample_csv):
        assert tx.monto > 0


def test_raw_transaction_monto_uses_debito_when_nonzero():
    tx = RawTransaction(
        fecha="01/01/2025",
        referencia="ref",
        codigo="TF",
        descripcion="test",
        debito=100.0,
        credito=0.0,
        balance=900.0,
    )
    assert tx.monto == 100.0
    assert tx.tipo == "debito"


def test_raw_transaction_monto_uses_credito_when_debito_zero():
    tx = RawTransaction(
        fecha="01/01/2025",
        referencia="ref",
        codigo="WC",
        descripcion="test",
        debito=0.0,
        credito=500.0,
        balance=1400.0,
    )
    assert tx.monto == 500.0
    assert tx.tipo == "credito"
