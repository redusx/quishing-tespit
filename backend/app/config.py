"""Ortam değişkenlerinden okunan ayarlar. Ayrıntılar: .env.example"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

try:  # .env dosyası varsa yükle (python-dotenv kurulu değilse sessizce geç)
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")
except ImportError:  # pragma: no cover
    pass

MAX_URL_LENGTH = 2048


def _path(value: str | None, default: Path) -> Path:
    if not value:
        return default
    path = Path(value)
    return path if path.is_absolute() else (BASE_DIR / path).resolve()


@dataclass(frozen=True)
class Settings:
    model_dir: Path
    metrics_file: Path
    feature_extractor: str
    cors_origins: list[str] = field(default_factory=list)


def get_settings() -> Settings:
    origins = os.getenv("QUISHING_CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    return Settings(
        model_dir=_path(os.getenv("QUISHING_MODEL_DIR"), BASE_DIR / "models"),
        metrics_file=_path(os.getenv("QUISHING_METRICS_FILE"), BASE_DIR / "metrics" / "experiment_results.json"),
        feature_extractor=os.getenv("QUISHING_FEATURE_EXTRACTOR", "app.features_example:extract_features"),
        cors_origins=[o.strip() for o in origins.split(",") if o.strip()],
    )
