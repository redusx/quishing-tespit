"""V15 modeli (Öğrenci 2 · Ömer) için tahmin adaptörü.

V15 bir sklearn tahmincisi değil; modeller/v15/risk.py içindeki kendi işlem hattıdır:
URL kanonikleştirme (baştaki www. ve utm_* parametreleri atılır) → karakter TF-IDF + doğrusal SVM
→ lojistik kalibrasyon → tek eşik. app/v15_risk.py, paketteki risk.py dosyasının değiştirilmemiş kopyasıdır.

models/ klasöründe gerekenler:
    model.joblib       V15 paketi ({"name", "models", "cal", "threshold"})
    lock.json          model.joblib SHA-256 değeri ve eşik; eşleşmezse model yüklenmez
    model_meta.json    {"model_type": "v15_bundle", "model_name", "model_version"}

Karar üç banttır:
    skor ≥ eşik (0,9157)                    → "malicious" (zararlı)
    uncertain_lower ≤ skor < eşik           → "uncertain" (şüpheli; model_meta.json → uncertain_lower)
    skor < uncertain_lower                  → "benign"
Eşik altı "güvenli" anlamına gelmez; model paketi deployment_ready=false olarak işaretlidir.

Standart dışı URL kuralı: V15'in ayrıştırıcısı ters bölü (\\) içeren bağlantıyı reddeder. Tarayıcılar ters bölüyü
"/" gibi açtığı için bağlantı bu haliyle skorlanır ve karar en az "uncertain" olur. Trad & Chehab verisinde
ayrıştırılamayan URL'lerin %94'ü oltalamaydı. Onarılamayan bağlantılar yine 422 döner.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from . import v15_risk
from .predictor import ModelNotAvailableError, Prediction


class V15InvalidUrlError(ValueError):
    """V15'in URL ayrıştırıcısı bağlantıyı kabul etmedi."""


@dataclass
class V15Predictor:
    bundle: dict[str, Any]
    meta: dict[str, Any]

    @property
    def model_name(self) -> str:
        return str(self.meta["model_name"])

    @property
    def model_version(self) -> str:
        return str(self.meta["model_version"])

    @property
    def threshold(self) -> float:
        return float(self.bundle["threshold"])

    @property
    def uncertain_lower(self) -> float | None:
        value = self.meta.get("uncertain_lower")
        return None if value is None else float(value)

    def _classify(self, probability: float) -> str:
        if probability >= self.threshold:
            return "malicious"
        lower = self.uncertain_lower
        if lower is not None and probability >= lower:
            return "uncertain"
        return "benign"

    @classmethod
    def load(cls, model_dir: Path, meta: dict[str, Any]) -> "V15Predictor":
        missing = [key for key in ("model_name", "model_version") if key not in meta]
        if missing:
            raise ModelNotAvailableError(f"model_meta.json içinde eksik alan: {', '.join(missing)}")
        if not (model_dir / "lock.json").exists():
            raise ModelNotAvailableError("V15 için models/lock.json gerekli (SHA-256 bütünlük kontrolü).")
        try:
            bundle = v15_risk.verified_model(model_dir)
        except Exception as exc:  # noqa: BLE001 - nedeni sağlık uç noktasında gösterilir
            raise ModelNotAvailableError(f"V15 modeli yüklenemedi ({type(exc).__name__}: {exc})") from exc
        lower = meta.get("uncertain_lower")
        if lower is not None and not (0.0 < float(lower) < float(bundle["threshold"])):
            raise ModelNotAvailableError("uncertain_lower 0 ile model eşiği arasında olmalı.")
        return cls(bundle=bundle, meta=meta)

    def score(self, url: str) -> float:
        try:
            parts = v15_risk.parts(url)
        except (ValueError, UnicodeError) as exc:
            raise V15InvalidUrlError("Model bu bağlantıyı ayrıştıramadı.") from exc
        return float(v15_risk.score(self.bundle, [parts])[0])

    def predict(self, url: str) -> Prediction:
        anomaly = None
        try:
            parts = v15_risk.parts(url)
        except (ValueError, UnicodeError) as exc:
            repaired = url.replace("\\", "/")
            try:
                parts = v15_risk.parts(repaired) if repaired != url else None
            except (ValueError, UnicodeError):
                parts = None
            if parts is None:
                raise V15InvalidUrlError("Model bu bağlantıyı ayrıştıramadı.") from exc
            anomaly = "Bağlantıda ters bölü (\\) var; tarayıcı bunu / gibi açar. Oltalamada kullanılan bir gizleme yöntemi."
        host, path, query, _fragment, _port, _user = parts
        probability = float(v15_risk.score(self.bundle, [parts])[0])
        if not 0.0 <= probability <= 1.0:
            raise ValueError("Geçersiz model çıktısı")
        prediction = self._classify(probability)
        if anomaly and prediction == "benign":
            prediction = "uncertain"
        # Modelin gördüğü kanonik girdi: www. ve utm_* parametreleri atılmış hali
        features: dict[str, str] = {"kanonik_sunucu": host, "kanonik_yol": "/" + path, "kanonik_sorgu": query or "—"}
        if anomaly:
            features["uyari"] = anomaly
        return Prediction(
            prediction=prediction,
            malicious_probability=probability,
            threshold=self.threshold,
            features=features,
            top_features=None,
            explanation_type=None,
        )
