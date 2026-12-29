"""API sözleşmesi (istek ve yanıt modelleri). Açıklama: docs/API_SOZLESMESI.md

Arayüzdeki frontend/src/api/schemas.ts dosyası bu modellerin TypeScript karşılığıdır.
Bir alanı değiştirirseniz iki dosyayı birlikte güncelleyin.
"""

from __future__ import annotations

from typing import Literal, Optional, Union

from pydantic import BaseModel, Field, NonNegativeInt, field_validator

from .config import MAX_URL_LENGTH
from .url_validation import validate_url

Probability = float  # 0–1 aralığı Field ile kısıtlanır
FeatureValue = Union[bool, int, float, str, None]


class AnalyzeRequest(BaseModel):
    url: str = Field(min_length=1, max_length=MAX_URL_LENGTH, examples=["https://ornek.com.tr/giris"])

    @field_validator("url")
    @classmethod
    def _check_url(cls, value: str) -> str:
        return validate_url(value)


class TopFeature(BaseModel):
    name: str
    # SHAP gibi yerel açıklamalarda işaretli olabilir: + zararlıya, - normale iter
    importance: float


class AnalyzeResponse(BaseModel):
    prediction: Literal["malicious", "benign", "uncertain"]
    malicious_probability: Probability = Field(ge=0, le=1)
    threshold: Optional[Probability] = Field(default=None, ge=0, le=1)
    model_name: str
    model_version: str
    features: dict[str, FeatureValue] = Field(default_factory=dict)
    top_features: Optional[list[TopFeature]] = None
    explanation_type: Optional[Literal["local", "global"]] = None


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    model_loaded: bool
    model_name: Optional[str] = None
    model_version: Optional[str] = None
    model_error: Optional[str] = None
    metrics_available: bool


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    detail: ErrorDetail


# ---------------------------------------------------------------------------
# Deney sonuçları (GET /api/metrics)
# ---------------------------------------------------------------------------


class ConfusionMatrix(BaseModel):
    tn: NonNegativeInt
    fp: NonNegativeInt
    fn: NonNegativeInt
    tp: NonNegativeInt


class ModelMetrics(BaseModel):
    accuracy: float = Field(ge=0, le=1)
    precision: float = Field(ge=0, le=1)
    recall: float = Field(ge=0, le=1)
    f1: float = Field(ge=0, le=1)
    false_positive_rate: float = Field(ge=0, le=1)
    roc_auc: Optional[float] = Field(default=None, ge=0, le=1)


class RocPoint(BaseModel):
    fpr: float = Field(ge=0, le=1)
    tpr: float = Field(ge=0, le=1)


class ModelReport(BaseModel):
    id: str
    name: str
    metrics: ModelMetrics
    confusion_matrix: Optional[ConfusionMatrix] = None
    roc_curve: Optional[list[RocPoint]] = None
    feature_importance: Optional[list[TopFeature]] = None


class DatasetInfo(BaseModel):
    description: Optional[str] = None
    train_size: Optional[NonNegativeInt] = None
    test_size: Optional[NonNegativeInt] = None
    positive_ratio: Optional[float] = Field(default=None, ge=0, le=1)
    split_strategy: Optional[str] = None


class EvaluationSet(BaseModel):
    """Çalışan modelin farklı test kümelerindeki sonucu (aynı model, farklı veri)."""

    id: str
    name: str
    description: Optional[str] = None
    n: NonNegativeInt
    tp: NonNegativeInt
    fn: NonNegativeInt
    tn: NonNegativeInt
    fp: NonNegativeInt
    recall: float = Field(ge=0, le=1)
    false_positive_rate: float = Field(ge=0, le=1)
    roc_auc: Optional[float] = Field(default=None, ge=0, le=1)
    brier: Optional[float] = Field(default=None, ge=0, le=1)
    ece: Optional[float] = Field(default=None, ge=0, le=1)


class RealQrTest(BaseModel):
    """Telefonla okutulmuş gerçek bir QR kodun çalışan modeldeki sonucu."""

    source: str
    url: str
    expected: Literal["normal", "zararlı"]
    score: float = Field(ge=0, le=1)
    prediction: Literal["malicious", "benign", "uncertain"]
    correct: bool


class BenchmarkRow(BaseModel):
    """Bir kıyas veri setinde bir modelin sonucu. ours=False: yayımlanmış çalışmadan alınan sayı."""

    model: str
    source: str
    ours: bool
    # Performans sayfasındaki yeri; boşsa satır yalnızca bu dosyada kayıt olarak durur
    group: Optional[Literal["ours", "ml_baseline", "literature"]] = None
    accuracy: Optional[Probability] = Field(default=None, ge=0, le=1)
    accuracy_std: Optional[float] = None
    f1: Optional[Probability] = Field(default=None, ge=0, le=1)
    roc_auc: Optional[Probability] = Field(default=None, ge=0, le=1)
    note: Optional[str] = None
    link: Optional[str] = None


class Benchmark(BaseModel):
    """Literatürle aynı veri ve aynı bölme düzeninde karşılaştırma."""

    id: str
    name: str
    description: Optional[str] = None
    protocol: str
    rows: list[BenchmarkRow]


class Goal(BaseModel):
    """Bitirme kabul ölçütü ve modelin buna göre durumu. met=None: ölçülemedi."""

    name: str
    target: str
    actual: str
    met: Optional[bool] = None
    note: Optional[str] = None


class MetricsReport(BaseModel):
    schema_version: str
    is_demo: bool
    title: str
    generated_at: str
    notes: Optional[str] = None
    dataset: Optional[DatasetInfo] = None
    models: list[ModelReport] = Field(min_length=1)
    evaluations: Optional[list[EvaluationSet]] = None
    real_qr_tests: Optional[list[RealQrTest]] = None
    goals: Optional[list[Goal]] = None
    benchmarks: Optional[list["Benchmark"]] = None
