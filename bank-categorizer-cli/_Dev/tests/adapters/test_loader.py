"""Tests for adapter loader — resolution and loading."""

import pytest
from pathlib import Path

from app.adapters.loader import load_adapter, resolve_adapter, list_adapters, BUILTIN_ADAPTERS_DIR
from app.adapters.schema import BankAdapter


BCR_YAML = BUILTIN_ADAPTERS_DIR / "bcr.yaml"

MINIMAL_ADAPTER_YAML = """\
name: "Minimal Bank"
id: "minimal"
detection:
  contains:
    - "UNIQUE_MARKER_XYZ"
csv:
  delimiter: ","
columns:
  fecha: "Date"
  descripcion: "Desc"
  debito: "Debit"
  credito: "Credit"
  balance: "Balance"
"""


@pytest.fixture
def minimal_adapter_file(tmp_path: Path) -> Path:
    f = tmp_path / "minimal.yaml"
    f.write_text(MINIMAL_ADAPTER_YAML, encoding="utf-8")
    return f


def test_load_adapter_bcr_yaml_succeeds():
    adapter = load_adapter(BCR_YAML)
    assert isinstance(adapter, BankAdapter)
    assert adapter.id == "bcr"
    assert adapter.name == "Costa Rica BCR"


def test_resolve_adapter_explicit_path_returns_explicit_source(minimal_adapter_file, tmp_path):
    csv = tmp_path / "statement.csv"
    csv.write_text("some content", encoding="utf-8")
    adapter, source = resolve_adapter(csv, explicit_adapter=minimal_adapter_file)
    assert source == "explicit"
    assert adapter.id == "minimal"


def test_resolve_adapter_adjacent_file_returns_adjacent_source(tmp_path):
    csv = tmp_path / "statement.csv"
    csv.write_text("some unrelated content", encoding="utf-8")
    adjacent = tmp_path / "bank-adapter.yaml"
    adjacent.write_text(MINIMAL_ADAPTER_YAML, encoding="utf-8")
    adapter, source = resolve_adapter(csv)
    assert source == "adjacent"
    assert adapter.id == "minimal"


def test_resolve_adapter_bcr_content_returns_builtin_source(tmp_path):
    csv = tmp_path / "statement.csv"
    csv.write_text(
        "Número de Clientes, ORLANDO BRUNO\nDetalle de Estado Bancario\n",
        encoding="utf-8",
    )
    adapter, source = resolve_adapter(csv)
    assert source == "built-in:bcr"
    assert adapter.id == "bcr"


def test_resolve_adapter_unrecognized_content_raises_file_not_found(tmp_path):
    csv = tmp_path / "statement.csv"
    csv.write_text("Name,Amount\nAlice,100\n", encoding="utf-8")
    with pytest.raises(FileNotFoundError):
        resolve_adapter(csv)


def test_list_adapters_includes_builtin_bcr():
    adapters = list_adapters()
    ids = [a["id"] for a in adapters]
    assert "bcr" in ids


def test_list_adapters_returns_source_field():
    adapters = list_adapters()
    for a in adapters:
        assert "source" in a
        assert "path" in a


def test_list_adapters_with_adjacent_includes_it(tmp_path):
    csv = tmp_path / "statement.csv"
    csv.write_text("content", encoding="utf-8")
    adjacent = tmp_path / "bank-adapter.yaml"
    adjacent.write_text(MINIMAL_ADAPTER_YAML, encoding="utf-8")
    adapters = list_adapters(csv)
    sources = [a["source"] for a in adapters]
    assert "adjacent" in sources
