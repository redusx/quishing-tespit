"""FastAPI uygulaması.

Çalıştırma (backend klasöründe):
    uvicorn app.main:app --reload --port 8000

Uç noktalar:
    GET  /api/health    Sunucu ve model durumu
    POST /api/analyze   Bir URL için model tahmini
    GET  /api/metrics   Deney sonuçları
    GET  /docs          Otomatik oluşturulan API dokümanı

Güvenlik: Sunucu analiz ettiği URL'ye hiçbir zaman bağlanmaz. Tahmin yalnızca
URL metninden çıkarılan özelliklerle yapılır.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .config import Settings, get_settings
from .metrics_store import MetricsFileError, load_metrics
from .predictor import FeatureMismatchError, Predictor, try_load_predictor
from .v15_predictor import V15InvalidUrlError
from .schemas import AnalyzeRequest, AnalyzeResponse, ErrorResponse, HealthResponse, MetricsReport

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("quishing")


def create_app(settings: Settings | None = None, predictor: Predictor | None = None) -> FastAPI:
    """Uygulamayı oluşturur. Testler kendi ayarlarını ve tahmin ediciyi verebilir."""
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if predictor is not None:
            app.state.predictor, app.state.model_error = predictor, None
        else:
            app.state.predictor, app.state.model_error = try_load_predictor(settings.model_dir, settings.feature_extractor)
        yield

    app = FastAPI(
        title="Quishing Tespit API",
        version="0.1.0",
        description="QR kodlardan çıkan bağlantıları makine öğrenmesi modeliyle değerlendiren araştırma prototipi.",
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "Accept"],
        allow_credentials=False,
    )

    @app.get("/api/health", response_model=HealthResponse, tags=["durum"])
    def health() -> HealthResponse:
        predictor_: Predictor | None = app.state.predictor
        return HealthResponse(
            model_loaded=predictor_ is not None,
            model_name=predictor_.model_name if predictor_ else None,
            model_version=predictor_.model_version if predictor_ else None,
            model_error=app.state.model_error,
            metrics_available=settings.metrics_file.exists(),
        )

    @app.post(
        "/api/analyze",
        response_model=AnalyzeResponse,
        tags=["analiz"],
        responses={
            422: {"description": "Geçersiz URL"},
            500: {"model": ErrorResponse, "description": "Özellik uyuşmazlığı veya model hatası"},
            503: {"model": ErrorResponse, "description": "Model yüklenmedi"},
        },
    )
    def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
        predictor_: Predictor | None = app.state.predictor
        if predictor_ is None:
            raise HTTPException(
                status_code=503,
                detail={
                    "code": "model_not_available",
                    "message": app.state.model_error or "Model henüz yüklenmedi.",
                },
            )
        try:
            result = predictor_.predict(request.url)
        except V15InvalidUrlError as exc:
            raise HTTPException(status_code=422, detail={"code": "invalid_url", "message": str(exc)}) from exc
        except FeatureMismatchError as exc:
            logger.error("Özellik uyuşmazlığı: %s", exc)
            raise HTTPException(status_code=500, detail={"code": "feature_mismatch", "message": str(exc)}) from exc
        except Exception as exc:  # noqa: BLE001
            logger.exception("Tahmin sırasında hata")
            raise HTTPException(
                status_code=500, detail={"code": "prediction_failed", "message": "Model tahmin üretemedi."}
            ) from exc

        return AnalyzeResponse(
            prediction=result.prediction,
            malicious_probability=result.malicious_probability,
            threshold=result.threshold,
            model_name=predictor_.model_name,
            model_version=predictor_.model_version,
            features=result.features,
            top_features=result.top_features,
            explanation_type=result.explanation_type,
        )

    @app.get(
        "/api/metrics",
        response_model=MetricsReport,
        tags=["deney sonuçları"],
        responses={404: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    )
    def metrics() -> MetricsReport:
        try:
            report = load_metrics(settings.metrics_file)
        except MetricsFileError as exc:
            raise HTTPException(status_code=500, detail={"code": "metrics_invalid", "message": str(exc)}) from exc
        if report is None:
            raise HTTPException(
                status_code=404,
                detail={"code": "metrics_not_available", "message": f"{settings.metrics_file.name} bulunamadı."},
            )
        return report

    return app


app = create_app()
