import asyncio
from contextlib import asynccontextmanager
import logging
from typing import Literal
from collections import Counter
from app.core.boundary import Admission, Boundary
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from fastapi.responses import JSONResponse
from app.api.v1.router import router
from app.schemas.contracts import ErrorResponse, ErrorDetail
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.core.config import Settings
from app.core.logging import configure_logging

class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"
    application: str = "Krishi Mitra AI"
    version: str = "0.1.0"

def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()
    configure_logging(settings.log_level)
    @asynccontextmanager
    async def lifespan(_application):
        if settings.vision_prewarm:
            from app.vision.service import prewarm, ScreeningUnavailable
            try:
                await asyncio.to_thread(prewarm)
            except ScreeningUnavailable as error:
                logging.getLogger(__name__).warning('Vision initialization unavailable: %s', error.category)
            except (RuntimeError, ImportError, ValueError):
                logging.getLogger(__name__).warning('Vision initialization unavailable: warmup failed')
        yield

    application = FastAPI(lifespan=lifespan, title="Krishi Mitra AI", version="0.1.0",
                          openapi_url="/openapi.json" if settings.docs_enabled else None)
    application.state.settings = settings
    application.state.request_totals = Counter()
    application.add_middleware(
        CORSMiddleware, allow_origins=settings.cors_origins,
        allow_credentials=True, allow_methods=["GET", "POST", "PUT"], allow_headers=["Accept", "Content-Type", "X-KM-Farm"],
    )

    application.state.admission = Admission()
    application.add_middleware(Boundary, settings=settings, admission=application.state.admission, totals=application.state.request_totals)

    @application.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        body = ErrorResponse(request_id=request.state.request_id, error=ErrorDetail(code="VALIDATION_ERROR", message="Request validation failed.", fields=["unexpected_field" if e["type"] == "extra_forbidden" else ".".join(map(str, e["loc"])) for e in exc.errors()[:16]]))
        return JSONResponse(status_code=422, content=body.model_dump(mode="json"))

    @application.exception_handler(HTTPException)
    async def http_error(request, exc):
        body = ErrorResponse(request_id=request.state.request_id, error=ErrorDetail(code=f"HTTP_{exc.status_code}", message=str(exc.detail)))
        return JSONResponse(status_code=exc.status_code, content=body.model_dump(mode="json"), headers=exc.headers)

    application.include_router(router)
    from app.vision.api import router as disease_router
    application.include_router(disease_router)
    from app.farm.api import router as farm_router
    application.include_router(farm_router)
    from app.farm.security import router as security_router
    application.include_router(security_router)
    from app.finance.api import router as finance_router
    application.include_router(finance_router)
    from app.forecasting.market_api import router as market_router
    application.include_router(market_router)
    from app.planner.api import router as planner_router
    application.include_router(planner_router)
    from app.cultivation.api import router as cultivation_router
    application.include_router(cultivation_router)
    from app.manager.api import router as manager_router
    application.include_router(manager_router)
    from app.environment.api import router as environment_router
    application.include_router(environment_router)
    from app.environment.evidence import router as evidence_router
    application.include_router(evidence_router)
    from app.planner.collective import router as collective_router
    application.include_router(collective_router)
    from app.environment.series import router as series_router
    application.include_router(series_router)
    from app.environment.review import router as environmental_review_router
    application.include_router(environmental_review_router)

    @application.get("/health", response_model=HealthResponse, tags=["Health"])
    def health() -> HealthResponse:
        return HealthResponse()

    return application

app = create_app()
