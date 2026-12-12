"""Model entegrasyon katmanı.

Model ekibinin teslim etmesi gerekenler (models/ klasörüne):

    model.joblib       predict_proba() yöntemi olan eğitilmiş model veya sklearn Pipeline
    model_meta.json    modelin adı, sürümü, özellik listesi ve karar eşiği

model_meta.json örneği:

    {
      "model_name": "Random Forest",
      "model_version": "1.0",
      "feature_names": ["url_length", "domain_length", "has_ip_address", "has_https"],
      "threshold": 0.5,
      "positive_label": 1,
      "uncertain_band": [0.4, 0.6],
      "explanation": "auto"
    }

    explanation: "shap"   -> tahmine özgü (yerel) SHAP açıklaması; shap kurulu olmalı
                 "global" -> modelin genel özellik önemleri (feature_importances_ / coef_)
                 "auto"   -> varsa global önem, yoksa açıklama yok (varsayılan)
                 "none"   -> açıklama döndürülmez

Model dosyası yoksa sunucu yine de başlar; /api/analyze 503 döner ve sahte tahmin üretmez.
"""

from __future__ import annotations

import importlib
import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Literal, Optional, Protocol

logger = logging.getLogger(__name__)

MODEL_FILE = "model.joblib"
META_FILE = "model_meta.json"
TOP_K = 6

FeatureExtractor = Callable[[str], dict[str, Any]]


class ModelNotAvailableError(RuntimeError):
    """Model dosyaları bulunamadı veya yüklenemedi."""


class FeatureMismatchError(RuntimeError):
    """Özellik çıkarıcı, modelin beklediği özellikleri üretmedi."""


@dataclass
class Prediction:
    prediction: Literal["malicious", "benign", "uncertain"]
    malicious_probability: float
    threshold: Optional[float]
    features: dict[str, Any]
    top_features: Optional[list[dict[str, float | str]]] = None
    explanation_type: Optional[Literal["local", "global"]] = None


class Predictor(Protocol):
    model_name: str
    model_version: str

    def predict(self, url: str) -> Prediction: ...


@dataclass
class ModelMeta:
    model_name: str
    model_version: str
    feature_names: list[str]
    threshold: float = 0.5
    positive_label: Any = 1
    uncertain_band: Optional[tuple[float, float]] = None
    explanation: Literal["auto", "shap", "global", "none"] = "auto"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ModelMeta":
        missing = [key for key in ("model_name", "model_version", "feature_names") if key not in data]
        if missing:
            raise ModelNotAvailableError(f"{META_FILE} içinde eksik alan: {', '.join(missing)}")
        band = data.get("uncertain_band")
        if band is not None:
            if len(band) != 2 or not (0 <= band[0] <= band[1] <= 1):
                raise ModelNotAvailableError("uncertain_band [alt, üst] biçiminde ve 0–1 aralığında olmalı.")
            band = (float(band[0]), float(band[1]))
        threshold = float(data.get("threshold", 0.5))
        if not 0 <= threshold <= 1:
            raise ModelNotAvailableError("threshold 0 ile 1 arasında olmalı.")
        explanation = data.get("explanation", "auto")
        if explanation not in ("auto", "shap", "global", "none"):
            raise ModelNotAvailableError('explanation "auto", "shap", "global" veya "none" olmalı.')
        names = data["feature_names"]
        if not isinstance(names, list) or not names or not all(isinstance(n, str) for n in names):
            raise ModelNotAvailableError("feature_names boş olmayan bir metin listesi olmalı.")
        return cls(
            model_name=str(data["model_name"]),
            model_version=str(data["model_version"]),
            feature_names=names,
            threshold=threshold,
            positive_label=data.get("positive_label", 1),
            uncertain_band=band,
            explanation=explanation,
        )


def load_feature_extractor(path: str) -> FeatureExtractor:
    """'paket.modul:fonksiyon' biçimindeki yolu içe aktarır."""
    module_name, _, func_name = path.partition(":")
    if not module_name or not func_name:
        raise ModelNotAvailableError(f"Özellik çıkarıcı yolu 'modül:fonksiyon' biçiminde olmalı: {path!r}")
    try:
        func = getattr(importlib.import_module(module_name), func_name)
    except (ImportError, AttributeError) as exc:
        raise ModelNotAvailableError(f"Özellik çıkarıcı yüklenemedi ({path}): {exc}") from exc
    if not callable(func):
        raise ModelNotAvailableError(f"{path} çağrılabilir bir fonksiyon değil.")
    return func


def classify(probability: float, threshold: float, band: Optional[tuple[float, float]]) -> Literal["malicious", "benign", "uncertain"]:
    if band is not None and band[0] <= probability < band[1]:
        return "uncertain"
    return "malicious" if probability >= threshold else "benign"


@dataclass
class JoblibPredictor:
    model: Any
    meta: ModelMeta
    extract_features: FeatureExtractor
    _positive_index: int = field(init=False, default=1)
    _explainer: Any = field(init=False, default=None)

    def __post_init__(self) -> None:
        if not hasattr(self.model, "predict_proba"):
            raise ModelNotAvailableError("Modelin predict_proba() yöntemi yok; olasılık üretmeyen modeller desteklenmez.")
        classes = list(getattr(self.model, "classes_", [0, 1]))
        if self.meta.positive_label not in classes:
            raise ModelNotAvailableError(
                f"positive_label ({self.meta.positive_label!r}) modelin sınıfları arasında yok: {classes}"
            )
        self._positive_index = classes.index(self.meta.positive_label)

    @property
    def model_name(self) -> str:
        return self.meta.model_name

    @property
    def model_version(self) -> str:
        return self.meta.model_version

    @classmethod
    def load(cls, model_dir: Path, extractor_path: str) -> "JoblibPredictor":
        model_path = model_dir / MODEL_FILE
        meta_path = model_dir / META_FILE
        if not model_path.exists() or not meta_path.exists():
            raise ModelNotAvailableError(
                f"Model dosyaları bulunamadı. {model_dir} klasörüne {MODEL_FILE} ve {META_FILE} eklenmeli."
            )
        try:
            meta = ModelMeta.from_dict(json.loads(meta_path.read_text(encoding="utf-8")))
        except json.JSONDecodeError as exc:
            raise ModelNotAvailableError(f"{META_FILE} geçerli bir JSON değil: {exc}") from exc

        import joblib  # yalnızca model varsa gerekir

        try:
            model = joblib.load(model_path)
        except Exception as exc:  # noqa: BLE001 - kullanıcıya nedenini göstermek için
            raise ModelNotAvailableError(
                f"{MODEL_FILE} açılamadı ({type(exc).__name__}: {exc}). Modeli eğitirken kullanılan kütüphane "
                "requirements.txt dosyasına aynı sürümle eklendi mi?"
            ) from exc
        return cls(model=model, meta=meta, extract_features=load_feature_extractor(extractor_path))

    # ------------------------------------------------------------------

    def _feature_row(self, features: dict[str, Any]) -> Any:
        missing = [name for name in self.meta.feature_names if name not in features]
        if missing:
            raise FeatureMismatchError(
                "Özellik çıkarıcı modelin beklediği özellikleri üretmedi. Eksik: " + ", ".join(missing)
            )
        row = {name: features[name] for name in self.meta.feature_names}
        try:
            import pandas as pd

            return pd.DataFrame([row], columns=self.meta.feature_names)
        except ImportError:  # pragma: no cover
            import numpy as np

            return np.array([[float(row[name]) for name in self.meta.feature_names]])

    def predict(self, url: str) -> Prediction:
        features = self.extract_features(url)
        row = self._feature_row(features)
        probability = float(self.model.predict_proba(row)[0][self._positive_index])
        top, kind = self._explain(row)
        return Prediction(
            prediction=classify(probability, self.meta.threshold, self.meta.uncertain_band),
            malicious_probability=min(1.0, max(0.0, probability)),
            threshold=self.meta.threshold,
            # Yalnızca modelin kullandığı özellikler döndürülür
            features={name: _jsonable(features[name]) for name in self.meta.feature_names},
            top_features=top,
            explanation_type=kind,
        )

    # ------------------------------------------------------------------

    def _final_estimator(self) -> Any:
        steps = getattr(self.model, "steps", None)
        return steps[-1][1] if steps else self.model

    def _explain(self, row: Any) -> tuple[Optional[list[dict[str, float | str]]], Optional[Literal["local", "global"]]]:
        mode = self.meta.explanation
        if mode == "none":
            return None, None
        if mode == "shap":
            local = self._shap(row)
            if local is not None:
                return local, "local"
            logger.warning("SHAP açıklaması üretilemedi; genel özellik önemine geçiliyor.")
        global_importance = self._global_importance()
        return (global_importance, "global") if global_importance else (None, None)

    def _shap(self, row: Any) -> Optional[list[dict[str, float | str]]]:
        try:
            import numpy as np
            import shap

            if self._explainer is None:
                self._explainer = shap.TreeExplainer(self._final_estimator())
            values = self._explainer.shap_values(row)
            if isinstance(values, list):  # sınıf başına liste
                values = values[self._positive_index]
            values = np.asarray(values)
            if values.ndim == 3:  # (örnek, özellik, sınıf)
                values = values[:, :, self._positive_index]
            contributions = values[0]
            pairs = sorted(zip(self.meta.feature_names, contributions), key=lambda p: abs(p[1]), reverse=True)
            return [{"name": n, "importance": float(v)} for n, v in pairs[:TOP_K]]
        except Exception as exc:  # noqa: BLE001
            logger.warning("SHAP hesaplanamadı: %s", exc)
            return None

    def _global_importance(self) -> Optional[list[dict[str, float | str]]]:
        estimator = self._final_estimator()
        importances = getattr(estimator, "feature_importances_", None)
        if importances is None:
            coef = getattr(estimator, "coef_", None)
            if coef is None:
                return None
            importances = [abs(float(c)) for c in list(coef[0])]
        importances = [float(v) for v in importances]
        if len(importances) != len(self.meta.feature_names):
            # Pipeline içinde özellik sayısı değişmişse (ör. one-hot) adlar eşleşmez; uydurma yapma.
            return None
        pairs = sorted(zip(self.meta.feature_names, importances), key=lambda p: abs(p[1]), reverse=True)
        return [{"name": n, "importance": v} for n, v in pairs[:TOP_K]]


def _jsonable(value: Any) -> Any:
    """numpy türlerini JSON'a uygun Python türlerine çevirir."""
    if isinstance(value, (bool, int, float, str)) or value is None:
        return value
    item = getattr(value, "item", None)
    return item() if callable(item) else str(value)


def try_load_predictor(model_dir: Path, extractor_path: str) -> tuple[Optional[Predictor], Optional[str]]:
    """Modeli yüklemeyi dener. Başarısız olursa (None, neden) döndürür; sunucu yine de çalışır."""
    try:
        meta_path = model_dir / META_FILE
        meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        if meta.get("model_type") == "v15_bundle":
            from .v15_predictor import V15Predictor  # döngüsel içe aktarmayı önlemek için burada

            predictor: Predictor = V15Predictor.load(model_dir, meta)
        else:
            predictor = JoblibPredictor.load(model_dir, extractor_path)
        logger.info("Model yüklendi: %s %s", predictor.model_name, predictor.model_version)
        return predictor, None
    except json.JSONDecodeError as exc:
        logger.warning("Model yüklenmedi: %s", exc)
        return None, f"{META_FILE} geçerli bir JSON değil: {exc}"
    except ModelNotAvailableError as exc:
        logger.warning("Model yüklenmedi: %s", exc)
        return None, str(exc)
