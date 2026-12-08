"""Deney sonuçlarının (metrics/experiment_results.json) okunması."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from pydantic import ValidationError

from .schemas import MetricsReport


class MetricsFileError(RuntimeError):
    """Sonuç dosyası var ama okunamıyor veya beklenen yapıda değil."""


def load_metrics(path: Path) -> Optional[MetricsReport]:
    """Dosya yoksa None döndürür; bozuksa MetricsFileError fırlatır.

    Dosya her istekte yeniden okunur; böylece model ekibi sonuçları güncellediğinde
    sunucuyu yeniden başlatmak gerekmez.
    """
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise MetricsFileError(f"{path.name} geçerli bir JSON değil: {exc}") from exc
    try:
        return MetricsReport.model_validate(data)
    except ValidationError as exc:
        raise MetricsFileError(f"{path.name} beklenen yapıda değil: {exc.errors()[:3]}") from exc
