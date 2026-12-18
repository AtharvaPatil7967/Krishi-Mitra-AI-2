import asyncio
from typing import Annotated
from fastapi import APIRouter, Query, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from app.integrations.http import SourceError
from app.services import markets as market_service
from app.services.weather import fetch_weather
import logging
from app.services import official_mandi, risk_service, selling_service
from app.schemas.selling import SellingOptions, SellingRequest, SellingResponse
from app.repositories.database import health as database_health
from fastapi import HTTPException
from app.schemas.contracts import *
from app.forecasting.service import forecast as historical_forecast

from app.vision.api import router as disease_router
router = APIRouter(prefix="/api/v1")
# Include separately at application root to retain its existing /api/v1 prefix.
ERRORS = {code: {"model": ErrorResponse} for code in (401, 403, 404, 409, 413, 415, 422, 429, 501, 503)}
# Keep the published OpenAPI reason phrases stable across Python versions.
ERRORS[413]['description'] = 'Request Entity Too Large'
ERRORS[422]['description'] = 'Unprocessable Entity'

def unavailable(request: Request):
    body = ErrorResponse(request_id=request.state.request_id, error=ErrorDetail(code="NOT_IMPLEMENTED", message="This service is planned and is not implemented."))
    return JSONResponse(status_code=501, content=body.model_dump(mode="json"))

@router.get("/commodities", response_model=DiscoveryResponse, responses=ERRORS)
@router.get("/markets", response_model=DiscoveryResponse, responses=ERRORS)
@router.get("/varieties", response_model=DiscoveryResponse, responses=ERRORS)
def discovery(request: Request, query: Annotated[DiscoveryQuery, Query()]):
    return guarded(lambda:market_service.discovery(request.url.path.rsplit('/',1)[-1],query))

@router.get("/markets/prices", response_model=PriceResponse, responses=ERRORS)
def prices(request: Request, query: Annotated[PriceQuery, Query()]):
    return guarded(lambda:market_service.prices(query))

@router.get("/markets/latest-reported", response_model=OfficialPrices, responses={503: ERRORS[503]})
def latest_reported(request: Request, response: Response, limit: int = Query(50,ge=1,le=100), offset: int = Query(0,ge=0,le=10000)):
    try:
        result = official_mandi.latest_prices(limit,offset)
        if result.items:
            response.headers['Cache-Control'] = 'no-store'
            return result
    except (SQLAlchemyError, HTTPException):
        pass
    body = ErrorResponse(request_id=request.state.request_id, error=ErrorDetail(
        code="OFFICIAL_PRICES_UNAVAILABLE",
        message="Latest reported mandi prices are unavailable while the source is under review.",
    ))
    return JSONResponse(status_code=503,content=body.model_dump(mode="json"),headers={"Cache-Control":"no-store"})


@router.post("/markets/forecast", response_model=ForecastResponse, responses=ERRORS)
def forecast(request: Request, body: ForecastRequest):
    return historical_forecast(body)

@router.get("/weather", response_model=WeatherResponse, responses=ERRORS)
def weather(request: Request, query: Annotated[WeatherQuery, Query()]):
    return guarded(lambda:fetch_weather(query.latitude,query.longitude,query.days))

@router.post("/weather/risks", response_model=RiskResponse, responses=ERRORS)
def risks(request: Request, body: RiskRequest): return guarded(lambda:risk_service.analyze(body))

@router.get('/weather/rules', responses=ERRORS)
def weather_rules(): return risk_service.capabilities()

def selling_action(action):
    try:
        return guarded(action)
    except HTTPException:
        raise
    except Exception:
        logging.getLogger(__name__).error("Unexpected selling simulator service failure")
        raise HTTPException(503, "Selling simulation temporarily unavailable.") from None


@router.get("/decisions/selling/options", response_model=SellingOptions, responses=ERRORS)
def selling_options():
    return selling_action(selling_service.options)


@router.post("/decisions/selling", response_model=SellingResponse, responses=ERRORS)
def selling(body: SellingRequest):
    return selling_action(lambda: selling_service.compare(body))


@router.post("/decisions/compare", response_model=CompareResponse, responses=ERRORS)
def compare(request: Request, body: CompareRequest): return unavailable(request)

from app.schemas.knowledge import EvidenceQuery, EvidenceResult, Scheme, SchemeResult
from app.services import rag_service

@router.get("/knowledge/search", response_model=EvidenceResult, responses=ERRORS)
def knowledge_search(query: Annotated[EvidenceQuery, Query()]):
    return guarded(lambda: rag_service.search(query))

@router.post("/knowledge/answer", response_model=EvidenceResult, responses=ERRORS)
@router.post("/knowledge/search", response_model=EvidenceResult, responses=ERRORS)
def knowledge_answer(body: EvidenceQuery):
    return guarded(lambda: rag_service.search(body))

@router.get("/schemes/search", response_model=SchemeResult, responses=ERRORS)
def scheme_search(query: Annotated[SearchQuery, Query()]):
    return guarded(lambda: rag_service.scheme_results(query.q, query.state_id, query.limit))

@router.get("/schemes", response_model=SchemeResult, responses=ERRORS)
def scheme_list(q: str = Query("",max_length=1000), state_id: str | None = Query(None,max_length=100),
                limit: int = Query(20,ge=1,le=20)):
    return guarded(lambda: rag_service.scheme_results(q,state_id,limit))

@router.get("/schemes/{scheme_id}", response_model=Scheme, responses=ERRORS)
def scheme_detail(scheme_id: str):
    return guarded(lambda: rag_service.scheme_results(code=scheme_id)["schemes"][0])

from app.agents import orchestrator
from app.agents.contracts import Reply, Turn

@router.post("/assistant/chat", response_model=Reply, responses=ERRORS)
async def chat(request: Request, body: Turn):
    async def disconnected():
        while (await request.receive())["type"] != "http.disconnect":
            pass

    work = asyncio.create_task(orchestrator.chat(body, request.state.request_id))
    monitor = asyncio.create_task(disconnected())
    try:
        done, _ = await asyncio.wait((work, monitor), return_when=asyncio.FIRST_COMPLETED)
        if work not in done:
            return JSONResponse({"status": "cancelled"}, status_code=499)
        response = await work
        return JSONResponse(content=response.model_dump(mode="json"), headers={"Cache-Control":"no-store"})
    finally:
        for task in (work, monitor):
            if not task.done():
                task.cancel()
        await asyncio.gather(work, monitor, return_exceptions=True)

@router.get("/evaluation/summary", response_model=EvaluationResponse, responses=ERRORS)
def evaluation(request: Request): return unavailable(request)


def guarded(action):
    try:return action()
    except SourceError as error:raise HTTPException(503,error.code) from None
    except SQLAlchemyError:raise HTTPException(503,"Database unavailable or schema not migrated.") from None

@router.get('/health/database',responses=ERRORS)
def database_status():return guarded(database_health)
