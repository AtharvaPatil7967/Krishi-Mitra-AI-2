from datetime import date
from typing import Literal
from pydantic import AwareDatetime, HttpUrl, model_validator
from app.schemas.contracts import Citation, Contract, Identifier, KnowledgeResponse, Passage, SearchQuery

class EvidenceQuery(SearchQuery):
    crop: Identifier | None = None
    topic: Identifier | None = None
    language: Identifier | None = None
    source: Identifier | None = None
    published_from: date | None = None
    published_to: date | None = None

    @model_validator(mode="after")
    def dates(self):
        if self.published_from and self.published_to and self.published_from > self.published_to:
            raise ValueError("Publication dates are reversed")
        return self

class EvidenceCitation(Citation):
    document_id: str
    version_id: str
    publisher: str
    section: str
    page: int | None
    authors: list[str]
    license: HttpUrl
    rights: list[str]
    start: int
    end: int

class Evidence(Passage):
    citation: EvidenceCitation
    crop: str
    topic: str
    geography: str
    score: float

class EvidenceResult(KnowledgeResponse):
    passages: list[Evidence]
    mode: Literal["retrieval_only"] = "retrieval_only"
    answer: None = None
    index_version: str

class Scheme(Contract):
    code: str
    title: str
    url: HttpUrl
    department: str
    geography: str
    application_url: HttpUrl
    purpose: str
    benefits: str | None
    eligibility: str | None
    documents: str | None
    application: str | None
    effective_from: date | None
    effective_to: date | None
    verified_on: date
    verified_at: AwareDatetime
    published_on: date | None
    section: str
    opening_status: Literal["unverified"] = "unverified"
    review_due: bool

class SchemeResult(KnowledgeResponse):
    schemes: list[Scheme]
