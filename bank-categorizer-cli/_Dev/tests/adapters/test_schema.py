"""Tests for BankAdapter Pydantic schema."""

import pytest
from pydantic import ValidationError

from app.adapters.schema import BankAdapter, FormatsConfig, ColumnMapping


VALID_ADAPTER_DICT = {
    "name": "Test Bank",
    "id": "test",
    "detection": {"contains": ["Test Header"]},
    "csv": {"delimiter": ","},
    "columns": {
        "fecha": "Date",
        "descripcion": "Description",
        "debito": "Debit",
        "credito": "Credit",
        "balance": "Balance",
    },
}


def test_valid_adapter_loads_without_error():
    adapter = BankAdapter.model_validate(VALID_ADAPTER_DICT)
    assert adapter.name == "Test Bank"
    assert adapter.id == "test"


def test_missing_name_raises_validation_error():
    data = {k: v for k, v in VALID_ADAPTER_DICT.items() if k != "name"}
    with pytest.raises(ValidationError):
        BankAdapter.model_validate(data)


def test_missing_id_raises_validation_error():
    data = {k: v for k, v in VALID_ADAPTER_DICT.items() if k != "id"}
    with pytest.raises(ValidationError):
        BankAdapter.model_validate(data)


def test_missing_detection_raises_validation_error():
    data = {k: v for k, v in VALID_ADAPTER_DICT.items() if k != "detection"}
    with pytest.raises(ValidationError):
        BankAdapter.model_validate(data)


def test_missing_csv_raises_validation_error():
    data = {k: v for k, v in VALID_ADAPTER_DICT.items() if k != "csv"}
    with pytest.raises(ValidationError):
        BankAdapter.model_validate(data)


def test_missing_columns_raises_validation_error():
    data = {k: v for k, v in VALID_ADAPTER_DICT.items() if k != "columns"}
    with pytest.raises(ValidationError):
        BankAdapter.model_validate(data)


def test_optional_referencia_defaults_to_none():
    adapter = BankAdapter.model_validate(VALID_ADAPTER_DICT)
    assert adapter.columns.referencia is None


def test_optional_codigo_defaults_to_none():
    adapter = BankAdapter.model_validate(VALID_ADAPTER_DICT)
    assert adapter.columns.codigo is None


def test_formats_defaults_are_correct():
    adapter = BankAdapter.model_validate(VALID_ADAPTER_DICT)
    assert adapter.formats.amount == "1,234.56"
    assert adapter.formats.date == "%d/%m/%Y"


def test_version_defaults_to_one():
    adapter = BankAdapter.model_validate(VALID_ADAPTER_DICT)
    assert adapter.version == 1


def test_header_row_defaults_to_zero():
    adapter = BankAdapter.model_validate(VALID_ADAPTER_DICT)
    assert adapter.csv.header_row == 0


def test_skip_columns_defaults_to_zero():
    adapter = BankAdapter.model_validate(VALID_ADAPTER_DICT)
    assert adapter.csv.skip_columns == 0


def test_header_row_and_skip_columns_accept_positive_values():
    data = {**VALID_ADAPTER_DICT, "csv": {"delimiter": ",", "header_row": 2, "skip_columns": 3}}
    adapter = BankAdapter.model_validate(data)
    assert adapter.csv.header_row == 2
    assert adapter.csv.skip_columns == 3
