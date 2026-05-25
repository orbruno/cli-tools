"""Parser for Costa Rica BCR (Banco de Costa Rica) bank statements."""

import io
import re
from typing import Optional

import pandas as pd

from .base import BaseParser, RawTransaction


class CostaRicaBCRParser(BaseParser):
    """Parser for BCR Costa Rica bank statements (USD and Colones)."""

    @property
    def name(self) -> str:
        return "Costa Rica BCR"

    def can_parse(self, content: str) -> bool:
        """Check if content looks like a BCR statement."""
        indicators = [
            "Detalle de Estado Bancario",
            "Fecha de Transacci",
            "Número de Clientes",
            "SINPE MOVIL",
            "Saldo Inicial",
        ]
        return any(indicator in content for indicator in indicators)

    def parse(self, content: str) -> list[RawTransaction]:
        """Parse BCR bank statement content."""
        # Find the start of transaction data (after "Detalle de Estado Bancario")
        lines = content.split("\n")

        # Find header line (contains "Fecha de Transacción")
        header_idx = None
        for i, line in enumerate(lines):
            if "Fecha de Transacci" in line:
                header_idx = i
                break

        if header_idx is None:
            raise ValueError("Could not find transaction header in BCR statement")

        # Extract just the transaction section
        # Stop at "Resumen de Estado Bancario" or empty lines
        transaction_lines = []
        for line in lines[header_idx:]:
            if "Resumen de Estado Bancario" in line:
                break
            if line.strip():
                transaction_lines.append(line)

        # Join and parse as CSV
        transaction_content = "\n".join(transaction_lines)

        df = pd.read_csv(
            io.StringIO(transaction_content),
            delimiter=",",
            dtype=str,
            skipinitialspace=True,
        )

        # Clean column names
        df.columns = [self._clean_column_name(col) for col in df.columns]

        # Map to standard column names
        column_map = {
            "fecha_de_transaccion": "fecha",
            "referencia_de_transaccion": "referencia",
            "codigo_de_transaccion": "codigo",
            "descripcion_de_transaccion": "descripcion",
            "debito_de_transaccion": "debito",
            "credito_de_transaccion": "credito",
            "balance_de_transaccion": "balance",
        }

        df = df.rename(columns=column_map)

        # Convert to transactions
        transactions = []
        for _, row in df.iterrows():
            try:
                tx = RawTransaction(
                    fecha=self._clean_value(row.get("fecha", "")),
                    referencia=self._clean_value(row.get("referencia", "")),
                    codigo=self._clean_value(row.get("codigo", "")),
                    descripcion=self._clean_value(row.get("descripcion", "")),
                    debito=self._parse_amount(row.get("debito", "0")),
                    credito=self._parse_amount(row.get("credito", "0")),
                    balance=self._parse_amount(row.get("balance", "0")),
                )
                # Skip empty or invalid transactions
                if tx.fecha and (tx.debito > 0 or tx.credito > 0):
                    transactions.append(tx)
            except (ValueError, TypeError):
                continue

        return transactions

    def _clean_column_name(self, name: str) -> str:
        """Normalize column name."""
        # Remove special chars, lowercase, replace spaces with underscore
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

    def _clean_value(self, value: Optional[str]) -> str:
        """Clean string value."""
        if pd.isna(value) or value is None:
            return ""
        return str(value).strip()

    def _parse_amount(self, value: Optional[str]) -> float:
        """Parse amount string to float."""
        if pd.isna(value) or value is None or value == "":
            return 0.0
        # Remove commas and convert
        clean = str(value).replace(",", "").strip()
        try:
            return float(clean)
        except ValueError:
            return 0.0


def get_parser() -> CostaRicaBCRParser:
    """Get Costa Rica BCR parser instance."""
    return CostaRicaBCRParser()
