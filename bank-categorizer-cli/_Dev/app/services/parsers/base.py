"""Base parser interface for bank statements."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path


@dataclass
class RawTransaction:
    """Raw transaction data from bank statement."""

    fecha: str
    referencia: str
    codigo: str
    descripcion: str
    debito: float
    credito: float
    balance: float

    @property
    def monto(self) -> float:
        """Get transaction amount (positive value)."""
        return self.debito if self.debito > 0 else self.credito

    @property
    def tipo(self) -> str:
        """Get transaction type."""
        return "debito" if self.debito > 0 else "credito"


class BaseParser(ABC):
    """Abstract base class for bank statement parsers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Parser name for identification."""
        ...

    @abstractmethod
    def can_parse(self, content: str) -> bool:
        """Check if this parser can handle the given content."""
        ...

    @abstractmethod
    def parse(self, content: str) -> list[RawTransaction]:
        """Parse content and return list of transactions."""
        ...

    def parse_file(self, file_path: Path) -> list[RawTransaction]:
        """Parse file and return list of transactions."""
        # Try different encodings common in Costa Rica/Latin America
        encodings = ["utf-8", "latin-1", "cp1252", "iso-8859-1"]

        for encoding in encodings:
            try:
                with open(file_path, "r", encoding=encoding) as f:
                    content = f.read()
                return self.parse(content)
            except UnicodeDecodeError:
                continue

        raise ValueError(f"Could not decode file {file_path} with any known encoding")
