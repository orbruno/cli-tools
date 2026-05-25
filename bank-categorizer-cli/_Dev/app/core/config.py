"""Configuration management using Pydantic Settings and YAML."""

from pathlib import Path
from functools import lru_cache
from typing import Optional

import yaml
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    """Application settings from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    google_api_key: str = Field(default="", alias="GOOGLE_API_KEY")

    # Default batch size for LLM processing
    batch_size: int = Field(default=25)


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


class CategoryConfig:
    """Category configuration loaded from YAML."""

    def __init__(self, config_path: Path):
        self.config_path = config_path
        self._data: dict = {}
        self._load()

    def _load(self) -> None:
        """Load YAML configuration."""
        if self.config_path.exists():
            with open(self.config_path, "r", encoding="utf-8") as f:
                self._data = yaml.safe_load(f) or {}

    @property
    def categories(self) -> list[dict]:
        """Get list of category definitions."""
        return self._data.get("categories", [])

    @property
    def category_names(self) -> list[str]:
        """Get list of category names for LLM."""
        return [cat["name"] for cat in self.categories]

    @property
    def default_category(self) -> str:
        """Get default category for uncategorized items."""
        return self._data.get("settings", {}).get("default_category", "Otros")

    @property
    def batch_size(self) -> int:
        """Get batch size from config or default."""
        return self._data.get("settings", {}).get("batch_size", 25)

    @property
    def projects(self) -> list[dict]:
        """Get list of project definitions."""
        return self._data.get("projects", [])

    @property
    def project_definitions(self) -> list[dict]:
        """Get projects formatted for BAML."""
        return [
            {
                "nombre": p.get("nombre", ""),
                "descripcion": p.get("descripcion", ""),
                "keywords": p.get("keywords", []),
                "fecha_inicio": p.get("fecha_inicio", ""),
                "fecha_fin": p.get("fecha_fin", ""),
            }
            for p in self.projects
        ]


def resolve_config_path(
    input_file: Path,
    explicit_config: Optional[Path] = None,
) -> Path:
    """
    Resolve category config path with priority:
    1. Explicit --config flag
    2. categories.yaml in same directory as input
    3. Default config in package
    """
    # Priority 1: Explicit config
    if explicit_config and explicit_config.exists():
        return explicit_config

    # Priority 2: Config next to input file
    input_dir = input_file.parent
    nearby_config = input_dir / "categories.yaml"
    if nearby_config.exists():
        return nearby_config

    # Priority 3: Default config in package
    package_root = Path(__file__).parent.parent.parent
    default_config = package_root / "config" / "categories.default.yaml"
    if default_config.exists():
        return default_config

    raise FileNotFoundError(
        f"No category config found. Searched:\n"
        f"  1. {explicit_config or 'Not specified'}\n"
        f"  2. {nearby_config}\n"
        f"  3. {default_config}"
    )


def load_categories(
    input_file: Path,
    explicit_config: Optional[Path] = None,
) -> CategoryConfig:
    """Load category configuration with auto-resolution."""
    config_path = resolve_config_path(input_file, explicit_config)
    return CategoryConfig(config_path)
