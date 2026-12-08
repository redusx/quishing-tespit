"""HTTP uç noktalarının testleri. fastapi ve httpx kurulu değilse atlanır."""

import json
import shutil
from pathlib import Path

import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from app.config import Settings  # noqa: E402
from app.main import create_app  # noqa: E402
from app.predictor import FeatureMismatchError, Prediction  # noqa: E402

EXAMPLE_METRICS = Path(__file__).resolve().parent.parent / "metrics" / "experiment_results.example.json"


class StubPredictor:
    """Yalnızca HTTP katmanını test etmek için sabit yanıt veren sahte tahmin edici (model değildir)."""

    model_name = "Stub"
    model_version = "test"

    def __init__(self, fail_with: Exception | None = None):
        self.fail_with = fail_with
        self.seen: list[str] = []

    def predict(self, url: str) -> Prediction:
        self.seen.append(url)
        if self.fail_with:
            raise self.fail_with
        return Prediction(
            prediction="malicious",
            malicious_probability=0.91,
            threshold=0.5,
            features={"url_length": len(url), "has_https": url.startswith("https")},
            top_features=[{"name": "url_length", "importance": 0.4}],
            explanation_type="local",
        )


def make_client(tmp_path, predictor=None, metrics=False):
    metrics_file = tmp_path / "experiment_results.json"
    if metrics:
        shutil.copy(EXAMPLE_METRICS, metrics_file)
    settings = Settings(
        model_dir=tmp_path / "models",
        metrics_file=metrics_file,
        feature_extractor="app.features_example:extract_features",
        cors_origins=["http://localhost:5173"],
    )
    return TestClient(create_app(settings, predictor=predictor))


def test_model_yokken_saglik_ve_503(tmp_path):
    with make_client(tmp_path) as client:
        health = client.get("/api/health").json()
        assert health["model_loaded"] is False
        assert "model.joblib" in health["model_error"]

        response = client.post("/api/analyze", json={"url": "https://ornek.com.tr/giris"})
        assert response.status_code == 503
        assert response.json()["detail"]["code"] == "model_not_available"


def test_basarili_analiz_sozlesmeye_uyar(tmp_path):
    stub = StubPredictor()
    with make_client(tmp_path, predictor=stub) as client:
        response = client.post("/api/analyze", json={"url": "https://ornek.com.tr/giris"})
        assert response.status_code == 200
        body = response.json()
        assert body["prediction"] == "malicious"
        assert body["malicious_probability"] == 0.91
        assert body["model_name"] == "Stub"
        assert body["explanation_type"] == "local"
        assert stub.seen == ["https://ornek.com.tr/giris"]


@pytest.mark.parametrize("url", ["javascript:alert(1)", "https://localhost/x", "", "https://a b.com"])
def test_gecersiz_url_422(tmp_path, url):
    stub = StubPredictor()
    with make_client(tmp_path, predictor=stub) as client:
        response = client.post("/api/analyze", json={"url": url})
        assert response.status_code == 422
        assert stub.seen == []


def test_ozellik_uyusmazligi_500(tmp_path):
    with make_client(tmp_path, predictor=StubPredictor(FeatureMismatchError("Eksik: x"))) as client:
        response = client.post("/api/analyze", json={"url": "https://ornek.com.tr/"})
        assert response.status_code == 500
        assert response.json()["detail"]["code"] == "feature_mismatch"


def test_metrics_yoksa_404_varsa_200(tmp_path):
    with make_client(tmp_path) as client:
        assert client.get("/api/metrics").status_code == 404
    with make_client(tmp_path, metrics=True) as client:
        response = client.get("/api/metrics")
        assert response.status_code == 200
        assert response.json()["is_demo"] is True


def test_bozuk_metrics_500(tmp_path):
    (tmp_path / "experiment_results.json").write_text(json.dumps({"x": 1}), encoding="utf-8")
    with make_client(tmp_path) as client:
        response = client.get("/api/metrics")
        assert response.status_code == 500
        assert response.json()["detail"]["code"] == "metrics_invalid"
