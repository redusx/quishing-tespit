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
        assert h["model_name"] == "KareKalkan"
        assert h["metrics_available"] is True

        analyze = client.post("/api/analyze", json={"url": "https://www.google.com"})
        assert analyze.status_code == 200
        body = analyze.json()
        assert body["prediction"] in {"malicious", "benign", "uncertain"}
        assert 0.0 <= body["malicious_probability"] <= 1.0
        assert set(body["features"]) == {"kanonik_sunucu", "kanonik_yol", "kanonik_sorgu"}
        assert body["explanation_type"] is None

        metrics = client.get("/api/metrics")
        assert metrics.status_code == 200
        m = metrics.json()
        assert m["is_demo"] is False
        assert [x["name"] for x in m["models"]] == ["KareKalkan"]
        groups = {r["group"] for r in m["benchmarks"][0]["rows"]}
        assert {"ours", "ml_baseline", "literature"} <= groups
        assert m["goals"] and m["real_qr_tests"] and m["evaluations"]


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


def test_v15_www_eklemek_skoru_degistirmez():
    """V8'in hatası: www. olmayan sunucuları zararlı sayıyordu."""
    settings = get_settings()
    if not (settings.model_dir / "model.joblib").exists():
        pytest.skip("model.joblib mevcut değil")
    with TestClient(create_app(settings)) as client:
        a = client.post("/api/analyze", json={"url": "https://google.com"}).json()
        b = client.post("/api/analyze", json={"url": "https://www.google.com"}).json()
    assert a["malicious_probability"] == pytest.approx(b["malicious_probability"])
    assert a["prediction"] == b["prediction"] == "benign"


def _client_or_skip():
    settings = get_settings()
    if not (settings.model_dir / "model.joblib").exists():
        pytest.skip("model.joblib mevcut değil")
    return TestClient(create_app(settings))


def test_v15_uc_bantli_karar():
    """Eşik altı ama 0,66 üstü skorlar 'şüpheli' (uncertain) olur; zararlı eşiği değişmez."""
    with _client_or_skip() as client:
        puma = client.post("/api/analyze", json={"url": "https://www.puma.com/?T3P5WQNM00254"}).json()
        google = client.post("/api/analyze", json={"url": "https://google.com"}).json()
    assert 0.66 <= puma["malicious_probability"] < puma["threshold"]
    assert puma["prediction"] == "uncertain"
    assert google["prediction"] == "benign"


def test_v15_ters_bolu_en_az_supheli():
    """Ters bölü içeren bağlantı 422 yerine tarayıcının açacağı haliyle skorlanır ve en az şüpheli olur."""
    with _client_or_skip() as client:
        r = client.post("/api/analyze", json={"url": "https://google.com\\arama"})
    assert r.status_code == 200
    body = r.json()
    assert body["prediction"] in {"uncertain", "malicious"}
    assert "ters bölü" in body["features"]["uyari"]
