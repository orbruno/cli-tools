"""Pydantic schema for bank adapter YAML files."""

from typing import Optional

from pydantic import BaseModel, Field


class DetectionConfig(BaseModel):
    contains: list[str]


class SkipUntilConfig(BaseModel):
    contains: str


class StopAtConfig(BaseModel):
    contains: str


class CsvConfig(BaseModel):
    delimiter: str = ","
    encodings: list[str] = ["utf-8", "latin-1", "cp1252", "iso-8859-1"]
    skip_until: Optional[SkipUntilConfig] = None
    stop_at: Optional[StopAtConfig] = None
    header_row: int = 0
    skip_columns: int = 0


class ColumnMapping(BaseModel):
    fecha: str
    descripcion: str
    debito: str
    credito: str
    balance: str
    referencia: Optional[str] = None
    codigo: Optional[str] = None


class FormatsConfig(BaseModel):
    amount: str = "1,234.56"
    date: str = "%d/%m/%Y"


class BankAdapter(BaseModel):
    name: str
    id: str
    version: int = 1
    detection: DetectionConfig
    csv: CsvConfig
    columns: ColumnMapping
    formats: FormatsConfig = Field(default_factory=FormatsConfig)
