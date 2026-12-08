import json
from pathlib import Path

import pytest

from app.metrics_store import MetricsFileError, load_metrics

EXAMPLE = Path(__file__).resolve().parent.parent / "metrics" / "experiment_results.example.json"


def test_ornek_dosya_semaya_uyar_ve_demo_olarak_isaretli():
    report = load_metrics(EXAMPLE)
    assert report is not None
    assert report.is_demo is True
    assert [m.name for m in report.models] == ["Logistic Regression", "Random Forest", "XGBoost"]


def test_ornek_dosyada_metrikler_matrisle_tutarli():
    report = load_metrics(EXAMPLE)
    for model in report.models:
        cm = model.confusion_matrix
        total = cm.tn + cm.fp + cm.fn + cm.tp
        assert model.metrics.accuracy == pytest.approx((cm.tp + cm.tn) / total, abs=1e-3)
        assert model.metrics.false_positive_rate == pytest.approx(cm.fp / (cm.fp + cm.tn), abs=1e-3)


def test_dosya_yoksa_none(tmp_path):
    assert load_metrics(tmp_path / "yok.json") is None


def test_bozuk_dosya_hata_verir(tmp_path):
    path = tmp_path / "bozuk.json"
    path.write_text("{", encoding="utf-8")
    with pytest.raises(MetricsFileError, match="JSON"):
        load_metrics(path)
    path.write_text(json.dumps({"models": []}), encoding="utf-8")
    with pytest.raises(MetricsFileError, match="yapıda"):
        load_metrics(path)
