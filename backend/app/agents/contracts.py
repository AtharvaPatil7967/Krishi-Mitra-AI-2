from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import ConfigDict, Field, JsonValue, SecretStr, model_validator

from app.schemas.contracts import (
    ChatRequest,
    ChatResponse,
    Citation,
    Contract,
    Provenance,
)
from app.schemas.knowledge import EvidenceCitation
from app.schemas.selling import SellingRequest

ToolName = Literal[
    "market",
    "forecast",
    "selling",
    "weather",
    "risk",
    "knowledge",
    "schemes",
    "disease",
]


class ScreeningReport(Contract):
    inference_id: UUID
    model_version: str = Field(min_length=1, max_length=120)
    outcome: Literal["predicted", "uncertain", "unsupported"]
    crop_id: str | None = Field(max_length=100)
    disease_id: str | None = Field(max_length=100)


class FarmContext(Contract):
    """Optional context for this research turn. There is no farm account or stored profile."""
    crop: Literal["tomato", "potato", "onion", "cabbage", "brinjal"]
    state: Literal["Chhattisgarh", "Meghalaya", "Punjab", "Rajasthan", "Maharashtra"] | None = None


class Turn(ChatRequest):
    screening: ScreeningReport | None = None
    session_token: SecretStr | None = Field(default=None, max_length=128)
    reset: bool = False
    scenario: SellingRequest | None = None
    farm_context: FarmContext | None = None

    @model_validator(mode="after")
    def one_attachment(self):
        if sum(value is not None for value in (self.scenario, self.screening, self.farm_context)) > 1:
            raise ValueError("Share one service input per turn.")
        return self


class Card(Contract):
    model_config = ConfigDict(str_strip_whitespace=False)

    data: dict[str, JsonValue] = Field(default_factory=dict)
    title: str
    text: str
    kind: Literal[
        "historical",
        "official",
        "hypothetical",
        "forecast",
        "exposure",
        "research",
        "scheme",
        "screening",
    ]
    citations: list[EvidenceCitation | Citation] = Field(default_factory=list)
    sources: list[Provenance] = Field(default_factory=list)


class Trace(Contract):
    tool: ToolName
    status: Literal["ok", "clarification", "unavailable", "no_evidence", "error"]
    record_id: UUID | None = None
    detail: str = ""
    cards: list[Card] = Field(default_factory=list)


class EvidenceReference(Contract):
    evidence_id: str
    tool: ToolName
    card_index: int = Field(ge=0)


class Reply(ChatResponse):
    tools: list[Trace]
    citations: list[EvidenceCitation | Citation]
    session_token: str
    mode: Literal["tool_assisted", "hosted_extractive"]
    provider_status: Literal[
        "disabled", "configured", "unavailable", "invalid_configuration"
    ]
    request_id: UUID
    usage: dict[str, int] | None = None
    citation_bindings: list[EvidenceReference] = Field(default_factory=list)
    composition_origin: Literal["local_tools", "mock_transport", "hosted_selection"] = "local_tools"


class Market(Contract):
    crop: str = Field(min_length=1, max_length=60, pattern=r"^[A-Za-z -]+$")
    market: str = Field(min_length=1, max_length=100, pattern=r"^[A-Za-z0-9 ()-]+$")
    on: date | None = None
    archive_only: bool = False
    reported_market: str | None = Field(default=None, min_length=1, max_length=100, pattern=r"^[A-Za-z0-9 ()-]+$")
    variety: str | None = Field(
        default=None, max_length=70, pattern=r"^[A-Za-z0-9 ()-]+$"
    )
    grade: str | None = Field(default=None, max_length=40, pattern=r"^[A-Za-z0-9 -]+$")


class Replay(Market):
    on: date
    variety: str = Field(min_length=1, max_length=70)
    grade: str = Field(min_length=1, max_length=40)
    days: int = Field(ge=1, le=365, strict=True)


class Place(Contract):
    latitude: float = Field(ge=-90, le=90, strict=True)
    longitude: float = Field(ge=-180, le=180, strict=True)
    days: int = Field(ge=1, le=7, strict=True)


class Exposure(Place):
    crop: str = Field(min_length=1, max_length=60)
    stage: Literal[
        "unknown", "flowering", "fruiting", "vegetative", "seedling", "harvest"
    ] = "unknown"


class SchemeQuery(Contract):
    query: str = Field(max_length=400)
    state: str | None = Field(default=None, max_length=60)


class Screening(Contract):
    report: ScreeningReport | None = None


class Simulation(Contract):
    scenario: SellingRequest
