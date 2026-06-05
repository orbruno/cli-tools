"""Bank adapter package — YAML-driven bank CSV parsing."""

from .schema import BankAdapter
from .loader import load_adapter, resolve_adapter, list_adapters
from .parser import AdapterParser

__all__ = ["BankAdapter", "load_adapter", "resolve_adapter", "list_adapters", "AdapterParser"]
