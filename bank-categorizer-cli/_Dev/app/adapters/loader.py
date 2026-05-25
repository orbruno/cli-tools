"""Adapter resolution and loading logic."""

from pathlib import Path
from typing import Optional

import yaml
from pydantic import ValidationError

from .schema import BankAdapter

BUILTIN_ADAPTERS_DIR = Path(__file__).parent / "builtin"


def load_adapter(path: Path) -> BankAdapter:
    """Load and validate a single adapter YAML. Raises ValueError on schema violation."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return BankAdapter.model_validate(data)
    except ValidationError as e:
        raise ValueError(f"Invalid adapter schema in {path}: {e}") from e


def _load_builtin_adapters() -> list[tuple[BankAdapter, Path]]:
    """Load all built-in adapters from the builtin directory."""
    adapters = []
    if not BUILTIN_ADAPTERS_DIR.exists():
        return adapters
    for yaml_path in sorted(BUILTIN_ADAPTERS_DIR.glob("*.yaml")):
        try:
            adapter = load_adapter(yaml_path)
            adapters.append((adapter, yaml_path))
        except (ValueError, OSError):
            continue
    return adapters


def _can_detect(adapter: BankAdapter, content: str) -> bool:
    """Check if any detection marker appears in the content."""
    return any(marker in content for marker in adapter.detection.contains)


def _read_file_content(file_path: Path, encodings: list[str]) -> str:
    """Read file content trying each encoding in order."""
    for encoding in encodings:
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Could not decode {file_path} with any known encoding")


def resolve_adapter(
    input_file: Path,
    explicit_adapter: Optional[Path] = None,
) -> tuple[BankAdapter, str]:
    """
    Returns (adapter, source) where source is one of:
    "explicit", "adjacent", "built-in:<id>"
    Raises FileNotFoundError if no adapter matches.
    """
    if explicit_adapter is not None:
        adapter = load_adapter(explicit_adapter)
        return adapter, "explicit"

    adjacent = input_file.parent / "bank-adapter.yaml"
    if adjacent.exists():
        adapter = load_adapter(adjacent)
        return adapter, "adjacent"

    builtin_adapters = _load_builtin_adapters()
    if builtin_adapters:
        default_encodings = ["utf-8", "latin-1", "cp1252", "iso-8859-1"]
        try:
            content = _read_file_content(input_file, default_encodings)
        except (OSError, ValueError):
            content = ""

        for adapter, _ in builtin_adapters:
            if _can_detect(adapter, content):
                return adapter, f"built-in:{adapter.id}"

    raise FileNotFoundError(
        f"No bank adapter found for {input_file}. "
        "Place a bank-adapter.yaml next to the file or pass --adapter."
    )


def list_adapters(input_file: Optional[Path] = None) -> list[dict]:
    """
    Returns list of dicts: {id, name, source, path}
    Includes all built-ins + adjacent file if input_file is given.
    """
    results = []

    for adapter, path in _load_builtin_adapters():
        results.append(
            {
                "id": adapter.id,
                "name": adapter.name,
                "source": f"built-in:{adapter.id}",
                "path": str(path),
            }
        )

    if input_file is not None:
        adjacent = input_file.parent / "bank-adapter.yaml"
        if adjacent.exists():
            try:
                adapter = load_adapter(adjacent)
                results.append(
                    {
                        "id": adapter.id,
                        "name": adapter.name,
                        "source": "adjacent",
                        "path": str(adjacent),
                    }
                )
            except (ValueError, OSError):
                pass

    return results
