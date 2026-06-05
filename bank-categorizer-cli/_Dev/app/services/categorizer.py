"""Bank transaction categorizer using BAML/LLM."""

from pathlib import Path
from typing import Optional
from dataclasses import dataclass

import pandas as pd

from app.core.config import load_categories, CategoryConfig
from app.services.parsers import RawTransaction


@dataclass
class CategorizedTransaction:
    """Transaction with LLM-assigned category and cleaned data."""

    fecha: str
    descripcion_original: str
    descripcion_limpia: str
    beneficiario: str
    categoria: str
    proyecto: str
    monto: float
    tipo: str


class BankCategorizer:
    """Orchestrates bank statement categorization."""

    def __init__(
        self,
        input_file: Path,
        config_path: Optional[Path] = None,
        adapter_path: Optional[Path] = None,
    ):
        from app.adapters import resolve_adapter, AdapterParser

        self.input_file = input_file
        self.config = load_categories(input_file, config_path)
        adapter, adapter_source = resolve_adapter(input_file, adapter_path)
        self.adapter = adapter
        self.adapter_source = adapter_source
        self.parser = AdapterParser(adapter)

    def process(self) -> list[CategorizedTransaction]:
        """Process bank statement and return categorized transactions."""
        # Parse raw transactions
        raw_transactions = self.parser.parse_file(self.input_file)

        if not raw_transactions:
            return []

        # Import BAML client (generated)
        try:
            from app.models.baml_client import b
            from app.models.baml_client.types import TransactionInput, ProjectDefinition
        except ImportError as e:
            raise ImportError(
                "BAML client not generated. Run: cd app/models/baml_src && baml-cli generate"
            ) from e

        # Build project definitions for BAML
        project_defs = [
            ProjectDefinition(
                nombre=p["nombre"],
                descripcion=p["descripcion"],
                keywords=p["keywords"],
                fecha_inicio=p["fecha_inicio"],
                fecha_fin=p["fecha_fin"],
            )
            for p in self.config.project_definitions
        ]

        # Process in batches
        batch_size = self.config.batch_size
        all_categorized = []

        for i in range(0, len(raw_transactions), batch_size):
            batch = raw_transactions[i : i + batch_size]

            # Convert to BAML input format
            inputs = [
                TransactionInput(
                    fecha=tx.fecha,
                    codigo=tx.codigo,
                    descripcion=tx.descripcion,
                    monto=tx.monto,
                    tipo=tx.tipo,
                )
                for tx in batch
            ]

            # Call LLM via BAML
            results = b.CategorizeTransactions(
                transactions=inputs,
                available_categories=self.config.category_names,
                projects=project_defs,
            )

            # Convert to our dataclass
            for result in results:
                categorized = CategorizedTransaction(
                    fecha=result.fecha,
                    descripcion_original=result.descripcion_original,
                    descripcion_limpia=result.descripcion_limpia,
                    beneficiario=result.beneficiario,
                    categoria=result.categoria,
                    proyecto=result.proyecto or "",
                    monto=result.monto,
                    tipo=result.tipo,
                )
                all_categorized.append(categorized)

        return all_categorized

    def to_dataframe(self, transactions: list[CategorizedTransaction]) -> pd.DataFrame:
        """Convert categorized transactions to DataFrame."""
        data = [
            {
                "fecha": tx.fecha,
                "descripcion_original": tx.descripcion_original,
                "descripcion_limpia": tx.descripcion_limpia,
                "beneficiario": tx.beneficiario,
                "categoria": tx.categoria,
                "proyecto": tx.proyecto,
                "monto": tx.monto,
                "tipo": tx.tipo,
            }
            for tx in transactions
        ]
        return pd.DataFrame(data)

    def to_csv(self, transactions: list[CategorizedTransaction], output_path: Path) -> None:
        """Export categorized transactions to CSV."""
        df = self.to_dataframe(transactions)
        df.to_csv(output_path, index=False, encoding="utf-8")
