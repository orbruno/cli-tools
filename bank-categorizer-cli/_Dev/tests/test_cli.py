"""CLI integration tests using Typer's test runner."""

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from app.errors import ExitCode
from app.main import app

runner = CliRunner()


@pytest.fixture
def sample_csv(tmp_path: Path, sample_bcr_content: str) -> Path:
    csv_file = tmp_path / "statement.csv"
    csv_file.write_text(sample_bcr_content, encoding="utf-8")
    return csv_file


# ---------------------------------------------------------------------------
# version
# ---------------------------------------------------------------------------

def test_version_exits_zero():
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0


def test_version_output_is_valid_json():
    result = runner.invoke(app, ["version"])
    data = json.loads(result.output)
    assert "version" in data


def test_version_contains_semver():
    result = runner.invoke(app, ["version"])
    data = json.loads(result.output)
    parts = data["version"].split(".")
    assert len(parts) == 3


# ---------------------------------------------------------------------------
# process --dry-run
# ---------------------------------------------------------------------------

def test_process_dry_run_exits_zero(sample_csv):
    result = runner.invoke(app, ["process", str(sample_csv), "--dry-run"])
    assert result.exit_code == 0, result.output


def test_process_dry_run_returns_json(sample_csv):
    result = runner.invoke(app, ["process", str(sample_csv), "--dry-run"])
    data = json.loads(result.output)
    assert data["dry_run"] is True


def test_process_dry_run_includes_adapter_info(sample_csv):
    result = runner.invoke(app, ["process", str(sample_csv), "--dry-run"])
    data = json.loads(result.output)
    assert "adapter" in data
    assert data["adapter"]["id"] == "bcr"


def test_process_dry_run_counts_transactions(sample_csv):
    result = runner.invoke(app, ["process", str(sample_csv), "--dry-run"])
    data = json.loads(result.output)
    assert data["transactions_found"] == 3


def test_process_dry_run_reports_output_path(sample_csv):
    result = runner.invoke(app, ["process", str(sample_csv), "--dry-run"])
    data = json.loads(result.output)
    assert data["output_file"].endswith("statement_categorized.csv")


def test_process_dry_run_custom_output(sample_csv, tmp_path):
    custom_out = tmp_path / "out.csv"
    result = runner.invoke(
        app, ["process", str(sample_csv), "--dry-run", "-o", str(custom_out)]
    )
    data = json.loads(result.output)
    assert data["output_file"] == str(custom_out.resolve())


def test_process_dry_run_does_not_write_file(sample_csv):
    result = runner.invoke(app, ["process", str(sample_csv), "--dry-run"])
    assert result.exit_code == 0
    default_output = sample_csv.parent / "statement_categorized.csv"
    assert not default_output.exists()


def test_process_missing_file_exits_nonzero():
    result = runner.invoke(app, ["process", "does_not_exist.csv"])
    assert result.exit_code != 0


# ---------------------------------------------------------------------------
# config show
# ---------------------------------------------------------------------------

def test_config_show_missing_arg_exits_two():
    result = runner.invoke(app, ["config", "show"])
    assert result.exit_code == ExitCode.ARGUMENT_MISUSE


def test_config_show_missing_arg_has_json_error():
    result = runner.invoke(app, ["config", "show"])
    payload = json.loads(result.output)
    assert "error" in payload
    assert "suggestion" in payload


def test_config_show_with_csv_exits_zero(sample_csv, temp_config_file):
    # temp_config_file is already at tmp_path/categories.yaml, adjacent to sample_csv
    result = runner.invoke(app, ["config", "show", str(sample_csv)])
    assert result.exit_code == 0, result.output


def test_config_show_returns_json(sample_csv, temp_config_file):
    result = runner.invoke(app, ["config", "show", str(sample_csv)])
    data = json.loads(result.output)
    assert "config_path" in data
    assert "categories" in data


# ---------------------------------------------------------------------------
# adapter list
# ---------------------------------------------------------------------------

def test_adapter_list_exits_zero():
    result = runner.invoke(app, ["adapter", "list"])
    assert result.exit_code == 0, result.output


def test_adapter_list_returns_json():
    result = runner.invoke(app, ["adapter", "list"])
    data = json.loads(result.output)
    assert "adapters" in data
    assert isinstance(data["adapters"], list)


def test_adapter_list_includes_bcr():
    result = runner.invoke(app, ["adapter", "list"])
    data = json.loads(result.output)
    ids = [a["id"] for a in data["adapters"]]
    assert "bcr" in ids
