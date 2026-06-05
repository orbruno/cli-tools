"""Tests for AdapterParser using the BCR adapter."""

import pytest
from pathlib import Path

from app.adapters.loader import load_adapter, BUILTIN_ADAPTERS_DIR
from app.adapters.parser import AdapterParser
from app.adapters.schema import BankAdapter


_BASE_ADAPTER_DICT = {
    "name": "Test Bank",
    "id": "test",
    "detection": {"contains": ["TEST_MARKER"]},
    "columns": {
        "fecha": "Date",
        "descripcion": "Description",
        "debito": "Debit",
        "credito": "Credit",
        "balance": "Balance",
    },
}


@pytest.fixture
def bcr_adapter():
    return load_adapter(BUILTIN_ADAPTERS_DIR / "bcr.yaml")


@pytest.fixture
def sample_csv(tmp_path: Path, sample_bcr_content: str) -> Path:
    csv_file = tmp_path / "statement.csv"
    csv_file.write_text(sample_bcr_content, encoding="utf-8")
    return csv_file


def test_can_parse_returns_true_for_bcr_content(bcr_adapter, sample_bcr_content):
    parser = AdapterParser(bcr_adapter)
    assert parser.can_parse(sample_bcr_content)


def test_can_parse_returns_false_for_unrelated_content(bcr_adapter):
    parser = AdapterParser(bcr_adapter)
    assert not parser.can_parse("Name,Amount\nAlice,100")


def test_parse_file_returns_three_transactions(bcr_adapter, sample_csv):
    parser = AdapterParser(bcr_adapter)
    transactions = parser.parse_file(sample_csv)
    assert len(transactions) == 3


def test_first_transaction_fecha(bcr_adapter, sample_csv):
    parser = AdapterParser(bcr_adapter)
    tx = parser.parse_file(sample_csv)[0]
    assert tx.fecha == "02/01/2025"


def test_first_transaction_is_debito(bcr_adapter, sample_csv):
    parser = AdapterParser(bcr_adapter)
    tx = parser.parse_file(sample_csv)[0]
    assert tx.tipo == "debito"
    assert tx.monto == pytest.approx(250.00)


def test_credit_transaction_detected(bcr_adapter, sample_csv):
    parser = AdapterParser(bcr_adapter)
    transactions = parser.parse_file(sample_csv)
    credit_txs = [t for t in transactions if t.tipo == "credito"]
    assert len(credit_txs) == 1
    assert credit_txs[0].monto == pytest.approx(1111.43)


def test_parser_name_matches_adapter(bcr_adapter):
    parser = AdapterParser(bcr_adapter)
    assert parser.name == "Costa Rica BCR"


def test_all_transactions_have_positive_monto(bcr_adapter, sample_csv):
    parser = AdapterParser(bcr_adapter)
    for tx in parser.parse_file(sample_csv):
        assert tx.monto > 0


def test_all_transactions_have_nonempty_fecha(bcr_adapter, sample_csv):
    parser = AdapterParser(bcr_adapter)
    for tx in parser.parse_file(sample_csv):
        assert tx.fecha


# --- FR-19: header_row and skip_columns ---

_CONTENT_WITH_HEADER_OFFSET = (
    "Metadata line 1\n"
    "Metadata line 2\n"
    "Date,Description,Debit,Credit,Balance\n"
    "01/01/2025,Test payment,50.00,0.00,100.00\n"
    "02/01/2025,Test income,0.00,75.00,175.00\n"
)

_CONTENT_WITH_LEADING_COLUMNS = (
    "Junk1,Junk2,Date,Description,Debit,Credit,Balance\n"
    "X,Y,01/01/2025,Test payment,50.00,0.00,100.00\n"
    "A,B,02/01/2025,Test income,0.00,75.00,175.00\n"
)


def test_header_row_skips_metadata_lines_before_header():
    adapter = BankAdapter.model_validate(
        {**_BASE_ADAPTER_DICT, "csv": {"delimiter": ",", "header_row": 2}}
    )
    parser = AdapterParser(adapter)
    transactions = parser.parse(_CONTENT_WITH_HEADER_OFFSET)
    assert len(transactions) == 2


def test_header_row_first_transaction_fecha():
    adapter = BankAdapter.model_validate(
        {**_BASE_ADAPTER_DICT, "csv": {"delimiter": ",", "header_row": 2}}
    )
    parser = AdapterParser(adapter)
    transactions = parser.parse(_CONTENT_WITH_HEADER_OFFSET)
    assert transactions[0].fecha == "01/01/2025"


def test_header_row_zero_is_default_behaviour(bcr_adapter, sample_csv):
    parser = AdapterParser(bcr_adapter)
    assert bcr_adapter.csv.header_row == 0
    assert len(parser.parse_file(sample_csv)) == 3


def test_skip_columns_discards_leading_columns():
    adapter = BankAdapter.model_validate(
        {**_BASE_ADAPTER_DICT, "csv": {"delimiter": ",", "skip_columns": 2}}
    )
    parser = AdapterParser(adapter)
    transactions = parser.parse(_CONTENT_WITH_LEADING_COLUMNS)
    assert len(transactions) == 2


def test_skip_columns_first_transaction_debito():
    adapter = BankAdapter.model_validate(
        {**_BASE_ADAPTER_DICT, "csv": {"delimiter": ",", "skip_columns": 2}}
    )
    parser = AdapterParser(adapter)
    transactions = parser.parse(_CONTENT_WITH_LEADING_COLUMNS)
    assert transactions[0].monto == pytest.approx(50.00)
    assert transactions[0].tipo == "debito"


def test_skip_columns_zero_is_default_behaviour(bcr_adapter, sample_csv):
    parser = AdapterParser(bcr_adapter)
    assert bcr_adapter.csv.skip_columns == 0
    assert len(parser.parse_file(sample_csv)) == 3
