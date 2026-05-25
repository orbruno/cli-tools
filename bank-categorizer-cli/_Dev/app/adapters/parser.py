"""Adapter-driven bank statement parser."""

import io
import re
from typing import Optional

import pandas as pd

from app.services.parsers.base import BaseParser, RawTransaction
from .schema import BankAdapter


class AdapterParser(BaseParser):
    """Parser that uses a BankAdapter YAML definition to parse bank statements."""

    def __init__(self, adapter: BankAdapter) -> None:
        self.adapter = adapter

    @property
    def name(self) -> str:
        return self.adapter.name

    def can_parse(self, content: str) -> bool:
        """Return True if any detection marker appears in the content."""
        return any(marker in content for marker in self.adapter.detection.contains)

    def parse(self, content: str) -> list[RawTransaction]:
        """Parse bank statement content using the adapter definition."""
        lines = content.split("\n")

        skip_until = self.adapter.csv.skip_until
        stop_at = self.adapter.csv.stop_at

        start_idx = 0
        if skip_until is not None:
            for i, line in enumerate(lines):
                if skip_until.contains in line:
                    start_idx = i
                    break

        selected_lines = []
        for line in lines[start_idx:]:
            if stop_at is not None and stop_at.contains in line:
                break
            if line.strip():
                selected_lines.append(line)

        if not selected_lines:
            return []

        header_row = self.adapter.csv.header_row
        if header_row > 0:
            selected_lines = selected_lines[header_row:]

        transaction_content = "\n".join(selected_lines)

        df = pd.read_csv(
            io.StringIO(transaction_content),
            delimiter=self.adapter.csv.delimiter,
            dtype=str,
            skipinitialspace=True,
        )

        skip_columns = self.adapter.csv.skip_columns
        if skip_columns > 0:
            df = df.iloc[:, skip_columns:]

        df.columns = [_clean_column_name(col) for col in df.columns]

        col_map = _build_column_map(df.columns.tolist(), self.adapter)
        df = df.rename(columns=col_map)

        transactions = []
        for _, row in df.iterrows():
            try:
                tx = RawTransaction(
                    fecha=_clean_value(row.get("fecha", "")),
                    referencia=_clean_value(row.get("referencia", "")),
                    codigo=_clean_value(row.get("codigo", "")),
                    descripcion=_clean_value(row.get("descripcion", "")),
                    debito=_parse_amount(row.get("debito", "0"), self.adapter.formats.amount),
                    credito=_parse_amount(row.get("credito", "0"), self.adapter.formats.amount),
                    balance=_parse_amount(row.get("balance", "0"), self.adapter.formats.amount),
                )
                if tx.fecha and (tx.debito > 0 or tx.credito > 0):
                    transactions.append(tx)
            except (ValueError, TypeError):
                continue

        return transactions

    def parse_file(self, file_path) -> list[RawTransaction]:
        """Parse file using adapter-configured encodings."""
        for encoding in self.adapter.csv.encodings:
            try:
                with open(file_path, "r", encoding=encoding) as f:
                    content = f.read()
                return self.parse(content)
            except UnicodeDecodeError:
                continue
        raise ValueError(
            f"Could not decode file {file_path} with any of: {self.adapter.csv.encodings}"
        )


def _clean_column_name(name: str) -> str:
    """Normalize column name: strip accents, lowercase, replace non-alphanumeric with _."""
    name = name.lower().strip()
    name = re.sub(r"[áàäâ]", "a", name)
    name = re.sub(r"[éèëê]", "e", name)
    name = re.sub(r"[íìïî]", "i", name)
    name = re.sub(r"[óòöô]", "o", name)
    name = re.sub(r"[úùüû]", "u", name)
    name = re.sub(r"[ñ]", "n", name)
    name = re.sub(r"[^a-z0-9]", "_", name)
    name = re.sub(r"_+", "_", name)
    return name.strip("_")


def _build_column_map(normalized_cols: list[str], adapter: BankAdapter) -> dict[str, str]:
    """Map normalized CSV column names to standard schema names."""
    mapping = adapter.columns
    pairs = [
        (mapping.fecha, "fecha"),
        (mapping.descripcion, "descripcion"),
        (mapping.debito, "debito"),
        (mapping.credito, "credito"),
        (mapping.balance, "balance"),
    ]
    if mapping.referencia is not None:
        pairs.append((mapping.referencia, "referencia"))
    if mapping.codigo is not None:
        pairs.append((mapping.codigo, "codigo"))

    result = {}
    for original_col, standard_name in pairs:
        normalized = _clean_column_name(original_col)
        if normalized in normalized_cols:
            result[normalized] = standard_name
    return result


def _clean_value(value: Optional[str]) -> str:
    """Clean a raw string value from CSV."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return ""
    try:
        if pd.isna(value):
            return ""
    except (TypeError, ValueError):
        pass
    return str(value).strip()


def _parse_amount(value: Optional[str], fmt: str) -> float:
    """Parse amount string to float using the adapter format spec."""
    if value is None:
        return 0.0
    try:
        if pd.isna(value):
            return 0.0
    except (TypeError, ValueError):
        pass
    if not isinstance(value, str) or not value.strip():
        return 0.0

    clean = value.strip()
    if fmt == "1.234,56":
        clean = clean.replace(".", "").replace(",", ".")
    else:
        clean = clean.replace(",", "")

    try:
        return float(clean)
    except ValueError:
        return 0.0
