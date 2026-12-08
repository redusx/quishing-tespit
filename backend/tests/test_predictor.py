"""Model yükleyicinin testleri.

Not: Buradaki küçük LogisticRegression yalnızca yükleme ve yanıt sözleşmesinin çalıştığını
doğrulamak için test sırasında geçici klasörde oluşturulur. Gerçek bir model değildir,
projeye dahil edilmez ve sonuçları anlamsızdır.
"""

import json
import socket

import pytest

joblib = pytest.importorskip("joblib")
pd = pytest.importorskip("pandas")
sklearn_linear = pytest.importorskip("sklearn.linear_model")
sklearn_ensemble = pytest.importorskip("sklearn.ensemble")

from app.features_example import extract_features  # noqa: E402
from app.predictor import (  # noqa: E402
    FeatureMismatchError,
    JoblibPredictor,
    ModelNotAvailableError,
    classify,
    try_load_predictor,
)
from app.schemas import AnalyzeResponse  # noqa: E402

FEATURES = ["url_length", "domain_length", "has_ip_address", "has_https", "special_character_count"]
EXTRACTOR = "app.features_example:extract_features"

URLS = [
    ("https://ornek.com.tr/", 0),
    ("https://universite.edu.tr/duyurular", 0),
    ("https://belediye.bel.tr/hizmetler/otopark", 0),
    ("https://kargo.com.tr/takip", 0),
    ("http://192.168.10.4/giris/hesap/dogrula.php?id=88&k=ab12", 1),
    ("http://ornekbank-guvenlik-dogrula.xyz/giris.php?u=1&t=9f8e7d", 1),
    ("http://10.0.0.7/login/verify-account/update?session=abcdef123456", 1),
    ("http://e-devlet-iade-basvuru.top/basvuru/form.php?tc=1&ref=xyz", 1),
]


def _write_model(tmp_path, estimator, meta_overrides=None):
    rows = [extract_features(url) for url, _ in URLS]
    X = pd.DataFrame(rows)[FEATURES].astype(float)
    y = [label for _, label in URLS]
    estimator.fit(X, y)
    joblib.dump(estimator, tmp_path / "model.joblib")
    meta = {"model_name": "Test modeli", "model_version": "0.0-test", "feature_names": FEATURES, "threshold": 0.5}
    meta.update(meta_overrides or {})
    (tmp_path / "model_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    return tmp_path


def test_model_yoksa_neden_bildirir(tmp_path):
    predictor, error = try_load_predictor(tmp_path, EXTRACTOR)
    assert predictor is None
    assert "model.joblib" in error


def test_bozuk_meta_dosyasini_reddeder(tmp_path):
    _write_model(tmp_path, sklearn_linear.LogisticRegression())
    (tmp_path / "model_meta.json").write_text("{bozuk", encoding="utf-8")
    with pytest.raises(ModelNotAvailableError, match="JSON"):
        JoblibPredictor.load(tmp_path, EXTRACTOR)


def test_eksik_meta_alanini_reddeder(tmp_path):
    _write_model(tmp_path, sklearn_linear.LogisticRegression())
    (tmp_path / "model_meta.json").write_text(json.dumps({"model_name": "x"}), encoding="utf-8")
    with pytest.raises(ModelNotAvailableError, match="feature_names"):
        JoblibPredictor.load(tmp_path, EXTRACTOR)


def test_gercek_sklearn_modeliyle_sozlesmeye_uygun_yanit(tmp_path):
    _write_model(tmp_path, sklearn_linear.LogisticRegression(max_iter=1000))
    predictor = JoblibPredictor.load(tmp_path, EXTRACTOR)
    result = predictor.predict("http://ornek-dogrula.xyz/giris.php?id=1")

    assert predictor.model_name == "Test modeli"
    assert 0.0 <= result.malicious_probability <= 1.0
    assert result.prediction in {"malicious", "benign", "uncertain"}
    assert set(result.features) == set(FEATURES)  # yalnızca modelin kullandığı özellikler
    assert result.explanation_type == "global"  # coef_ tabanlı genel önem
    assert {f["name"] for f in result.top_features} <= set(FEATURES)

    response = AnalyzeResponse(
        prediction=result.prediction,
        malicious_probability=result.malicious_probability,
        threshold=result.threshold,
        model_name=predictor.model_name,
        model_version=predictor.model_version,
        features=result.features,
        top_features=result.top_features,
        explanation_type=result.explanation_type,
    )
    assert response.model_dump()["features"]["has_https"] is False


def test_random_forest_genel_onem_dondurur(tmp_path):
    _write_model(tmp_path, sklearn_ensemble.RandomForestClassifier(n_estimators=5, random_state=0))
    result = JoblibPredictor.load(tmp_path, EXTRACTOR).predict("https://ornek.com.tr/")
    assert result.explanation_type == "global"
    assert len(result.top_features) > 0


def test_aciklama_kapaliysa_aciklama_uydurmaz(tmp_path):
    _write_model(tmp_path, sklearn_linear.LogisticRegression(), {"explanation": "none"})
    result = JoblibPredictor.load(tmp_path, EXTRACTOR).predict("https://ornek.com.tr/")
    assert result.top_features is None
    assert result.explanation_type is None


def test_ozellik_uyusmazligini_acikca_bildirir(tmp_path):
    _write_model(tmp_path, sklearn_linear.LogisticRegression())
    meta = json.loads((tmp_path / "model_meta.json").read_text(encoding="utf-8"))
    meta["feature_names"] = FEATURES + ["domain_age_days"]
    (tmp_path / "model_meta.json").write_text(json.dumps(meta), encoding="utf-8")
    predictor = JoblibPredictor.load(tmp_path, EXTRACTOR)
    with pytest.raises(FeatureMismatchError, match="domain_age_days"):
        predictor.predict("https://ornek.com.tr/")


def test_tahmin_sirasinda_ag_istegi_yapilmaz(tmp_path, monkeypatch):
    _write_model(tmp_path, sklearn_linear.LogisticRegression())
    predictor = JoblibPredictor.load(tmp_path, EXTRACTOR)

    def no_network(*args, **kwargs):
        raise AssertionError("Hedef siteye ağ bağlantısı denendi!")

    monkeypatch.setattr(socket.socket, "connect", no_network)
    monkeypatch.setattr(socket, "create_connection", no_network)
    monkeypatch.setattr(socket, "getaddrinfo", no_network)
    predictor.predict("https://kotu-site-ornegi.xyz/giris")


@pytest.mark.parametrize(
    "probability, band, expected",
    [
        (0.9, None, "malicious"),
        (0.5, None, "malicious"),
        (0.49, None, "benign"),
        (0.45, (0.4, 0.6), "uncertain"),
        (0.6, (0.4, 0.6), "malicious"),
        (0.39, (0.4, 0.6), "benign"),
    ],
)
def test_karar_esigi(probability, band, expected):
    assert classify(probability, 0.5, band) == expected
