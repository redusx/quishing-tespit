"""Gerçek entegre model, özellik çıkarıcı ve deney metrikleri için uçtan uca API testleri."""

from __future__ import annotations

import socket

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import create_app


def test_gercek_model_ve_metrik_entegrasyonu(monkeypatch):
    def ag_yasak(*_args, **_kwargs):
        raise AssertionError("Tahmin sırasında ağ çağrısı yapılmamalı")

    monkeypatch.setattr(socket, "create_connection", ag_yasak)
    settings = get_settings()
    if not (settings.model_dir / "model.joblib").exists():
        pytest.skip("model.joblib mevcut değil")

    with TestClient(create_app(settings)) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        h = health.json()
        assert h["model_loaded"] is True
        assert h["model_name"].startswith("V8")
        assert h["metrics_available"] is True

        analyze = client.post("/api/analyze", json={"url": "https://www.google.com"})
        assert analyze.status_code == 200
        body = analyze.json()
        assert body["prediction"] in {"malicious", "benign", "uncertain"}
        assert 0.0 <= body["malicious_probability"] <= 1.0
        assert set(body["features"]) == {"host_text", "route_text"}
        assert body["explanation_type"] is None

        metrics = client.get("/api/metrics")
        assert metrics.status_code == 200
        m = metrics.json()
        assert m["is_demo"] is False
        assert [model["name"] for model in m["models"]] == ["V8 Metin Modeli"]


@pytest.mark.parametrize(
    "url",
    ["https://www.nike.com/tr/", "https://www.adidas.com.tr/tr", "https://www.nike.com/tr/t/air-max-90-ayakkabisi-6n8tKB/CN8490-002"],
)
def test_v8_yollu_marka_sayfalarini_zararli_saymaz(url):
    """Eski modelin hatası: alan adından sonra yol olan her bağlantıyı zararlı sayıyordu."""
    settings = get_settings()
    if not (settings.model_dir / "model.joblib").exists():
        pytest.skip("model.joblib mevcut değil")
    with TestClient(create_app(settings)) as client:
        body = client.post("/api/analyze", json={"url": url}).json()
    assert body["prediction"] != "malicious", body
