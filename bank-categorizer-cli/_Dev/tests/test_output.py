"""Tests for app.output — TTY detection and output helpers."""

import io
import json
import sys

import pytest

from app.output import is_tty, print_error, print_json, print_ndjson_line


def test_is_tty_false_when_no_color_set(monkeypatch):
    monkeypatch.setenv("NO_COLOR", "1")
    assert not is_tty()


def test_is_tty_false_when_not_terminal(monkeypatch):
    monkeypatch.setattr(sys, "stdout", io.StringIO())
    assert not is_tty()


def test_print_json_writes_valid_json(capsys):
    print_json({"key": "value", "num": 42})
    captured = capsys.readouterr()
    parsed = json.loads(captured.out)
    assert parsed == {"key": "value", "num": 42}


def test_print_json_pretty_prints(capsys):
    print_json({"a": 1})
    captured = capsys.readouterr()
    assert "\n" in captured.out


def test_print_json_handles_unicode(capsys):
    print_json({"name": "José Rodríguez"})
    captured = capsys.readouterr()
    assert "José Rodríguez" in captured.out


def test_print_ndjson_line_is_single_line(capsys):
    print_ndjson_line({"id": "tx_001", "amount": 100})
    captured = capsys.readouterr()
    lines = [l for l in captured.out.splitlines() if l.strip()]
    assert len(lines) == 1
    parsed = json.loads(lines[0])
    assert parsed["id"] == "tx_001"


def test_print_error_writes_to_stderr(capsys):
    print_error(
        what="something failed",
        reason="because of X",
        suggestion="try Y",
        help_cmd="bank-cat --help",
    )
    captured = capsys.readouterr()
    assert captured.out == ""
    payload = json.loads(captured.err)
    assert payload["error"] == "something failed"
    assert payload["reason"] == "because of X"
    assert payload["suggestion"] == "try Y"
    assert payload["help"] == "bank-cat --help"
