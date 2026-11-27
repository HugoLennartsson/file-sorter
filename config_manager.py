from __future__ import annotations

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Any, Mapping

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent / "config.json"


def normalize_extension(extension: str) -> str:
    """Normalize a file extension to lowercase with a leading dot."""
    cleaned = extension.strip().lower()
    if not cleaned:
        return ""
    if not cleaned.startswith("."):
        cleaned = f".{cleaned}"
    return cleaned


def normalize_mappings(mappings: Mapping[str, str]) -> dict[str, str]:
    """Return a cleaned extension-to-folder dictionary, dropping incomplete entries."""
    normalized: dict[str, str] = {}
    for raw_ext, raw_folder in mappings.items():
        ext = normalize_extension(str(raw_ext))
        folder = str(raw_folder).strip()
        if ext and folder:
            normalized[ext] = folder
    return normalized


@dataclass
class SorterConfig:
    """Configuration state for folder monitoring and extension mappings."""

    track_path: str = ""
    mappings: dict[str, str] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SorterConfig:
        """Build a normalized SorterConfig from a raw JSON mapping."""
        if not isinstance(data, Mapping):
            raise ValueError("Configuration data must be a JSON object.")

        track_path = str(data.get("track_path", "")).strip()
        raw_mappings = data.get("mappings", {})
        if not isinstance(raw_mappings, Mapping):
            raise ValueError("Configuration 'mappings' must be a JSON object.")

        return cls(
            track_path=track_path,
            mappings=normalize_mappings(raw_mappings),
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize this configuration to a JSON-compatible dictionary."""
        return {
            "track_path": self.track_path.strip(),
            "mappings": normalize_mappings(self.mappings),
        }


class ConfigManager:
    """Loads and saves SorterConfig from a JSON file on disk."""

    def __init__(self, config_path: str | Path | None = None) -> None:
        self.config_path = Path(config_path) if config_path is not None else DEFAULT_CONFIG_PATH

    def load(self) -> SorterConfig:
        """Load configuration from disk, returning defaults if the file does not exist."""
        try:
            with self.config_path.open("r", encoding="utf-8") as handle:
                raw_data = json.load(handle)
        except FileNotFoundError:
            return SorterConfig()
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSON in config file '{self.config_path}': {exc}") from exc

        return SorterConfig.from_dict(raw_data)

    def save(self, config: SorterConfig) -> SorterConfig:
        """Normalize and persist the given configuration to disk."""
        normalized = SorterConfig.from_dict(config.to_dict())
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with self.config_path.open("w", encoding="utf-8") as handle:
            json.dump(normalized.to_dict(), handle, indent=4)
        return normalized
