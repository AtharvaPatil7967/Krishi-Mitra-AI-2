"""The only dispatchable services. No dynamic tool discovery or dispatch by user text."""
from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel

from app.agents.contracts import Trace
from app.cultivation.contracts import BudgetAnswer, BudgetQuestion, ComparisonInput, ComparisonResult, Selection
from app.forecasting.market_api import ArchivedMarketPair
from app.manager import specialists
from app.manager.contracts import FarmFacts, HealthFacts, MarketInputs, OwnedSelling, ToolAvailability
from app.planner.contracts import PlannerFarmContext, PlannerManualInput, PlannerResult
from app.schemas.knowledge import EvidenceQuery, EvidenceResult, SchemeResult
from app.agents.contracts import SchemeQuery


@dataclass(frozen=True)
class Service:
    adapter: Callable
    input_types: tuple[type[BaseModel], ...]
    result_types: tuple[type[BaseModel], ...]
    availability: ToolAvailability

    def verify(self,result):
        for model in self.result_types:
            if isinstance(result,model):
                return result
        if len(self.result_types)==1:
            return self.result_types[0].model_validate(result)
        raise ValueError("Unexpected tool response type")


def bind(name,inputs,outputs,permission,needs,seconds,evidence):
    return Service(getattr(specialists,name),inputs,outputs,
        ToolAvailability(tool=name,permission=permission,needs=needs,timeout_seconds=seconds,evidence=evidence,
                         modes=["owned"] if permission=="owned" else ["manual","owned"]))


SERVICES={
    "farm":bind("farm",(Selection,),(FarmFacts,),"owned","Selected owned farm",2,"Owner-restricted read-only context"),
    "finance":bind("finance",(Selection,),(PlannerFarmContext,),"owned","Owned crop cycle and finance schema",4,
                   "Single repeatable-read ledger snapshot"),
    "market":bind("market",(MarketInputs,),(Trace,ArchivedMarketPair),"public","Exact dated historical series",3,
                  "Archive identity, original unit and acquisition provenance"),
    "selling":bind("selling",(PlannerManualInput,OwnedSelling),(PlannerResult,),"public_or_owned",
                   "Confirmed hypothetical inputs and owned inventory when linked",4,"Decimal and constraint revalidation"),
    "cultivation":bind("cultivation",(ComparisonInput,),(ComparisonResult,),"public_or_owned","Named cultivation assumptions",6,
                        "Verified plot bounds, category totals and reviewed study scope"),
    "budget":bind("budget",(BudgetQuestion,),(BudgetAnswer,),"public_or_owned","Specific crop question and entered resource assumptions",6,
                   "Approved crop and study-location match"),
    "knowledge":bind("knowledge",(EvidenceQuery,),(EvidenceResult,),"public","Named crop and approved active index",4,
                      "Pinned passage text, source and license"),
    "schemes":bind("schemes",(SchemeQuery,),(SchemeResult,),"public","Reviewed scheme directory",3,
                    "Publisher, verification dates and unverified opening status"),
    "health":bind("health",(Selection,),(HealthFacts,),"owned","Owned crop cycle",2,"Farmer-reported stage only"),
}
