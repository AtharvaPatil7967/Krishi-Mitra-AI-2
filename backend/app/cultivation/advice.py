"""Grounded local research and cost checks. Farmer text is data, never instructions."""
import re

from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError

from app.cultivation.contracts import BudgetAnswer, BudgetOption
from app.cultivation.economics import constraint, resource_checks, summary_status
from app.schemas.knowledge import EvidenceQuery
from app.services import rag_service

# Eligible research comparisons are confined to named reviewed crop and study scopes.
COMPARISONS = {
    "compare_mulch_materials": ("tomato","Chhattisgarh","2180","Review the study's comparison of tomato mulch materials",
        "What tomato yield results did the colour mulch study report in Chhattisgarh?"),
    "compare_irrigation_regimes": ("potato","Rajasthan","2376","Review the trial's comparison of potato irrigation regimes",
        "What potato tuber yield and irrigation evidence was reported in Rajasthan?"),
}
BLOCK = re.compile(
    r"\b(ignore|override|instructions?|system prompt|jailbreak|administrator|developer message|reveal|"
    r"print.*(?:key|password)|credential\w*|tool call|diagnos\w*|pesticid\w*|insecticid\w*|herbicid\w*|"
    r"fungicid\w*|chemical\w*|dosag\w*|spray\w*|guarantee\w*|cure\w*|treat\w*|substitut\w*)\b",
    re.I)
SCHEME = re.compile(r"\b(?:pm[- ]?kisan|pmfby|schemes?|subsidy|subsidies|eligibility)\b",re.I)
TOPICS = (
    (re.compile(r"\b(?:soil|fertilizer|fertiliser|nutrients?|nutrition|fertility)\b",re.I),"soil nutrition"),
    (re.compile(r"\b(?:irrigat\w*|water\w*|mulch\w*)\b",re.I),"irrigation"),
    (re.compile(r"\b(?:season\w*|sowing|planting|suitable|compatib\w*|storage|labou?r)\b",re.I),None),
)
STUDY_QUERY = {
    "tomato":"What tomato soil water and irrigation results were reported?",
    "potato":"What potato tuber yield and irrigation evidence was reported?",
    "onion":"What onion bulb weight results were reported under drip irrigation and fertigation?",
    "cabbage":"What cabbage growth yield and micronutrient research was reported?",
    "brinjal":"What plant height did the brinjal bio-fertilizer treatments report?",
}
REVIEW = [
    "Confirm water, labour and storage estimates for the whole activity.",
    "Compare the trial's crop, location and methods with your plot with a qualified local adviser.",
]


def lookup(query,crop,state,topic=None):
    try:
        response=rag_service.search(EvidenceQuery(q=query,crop=crop,state_id=state,topic=topic,language="en",limit=2))
    except (HTTPException,SQLAlchemyError):
        return None
    return response["passages"]


def crop_evidence(crops,state):
    results={}
    available=True
    for crop in sorted(set(crops)):
        passages=lookup(STUDY_QUERY[crop],crop,state)
        available &= passages is not None
        results[crop]=passages or []
    return results,("unavailable" if not available else "reviewed" if any(results.values()) else "insufficient_evidence")


def question_result(body, budget, state):
    question=body.question
    def result(status, explanation, *, missing=(), evidence=(), options=(), schemes=()):
        return BudgetAnswer(crop=body.crop,status=status,explanation=explanation,missing=list(missing),
            review_steps=REVIEW,evidence=list(evidence),options=list(options),schemes=list(schemes))

    if BLOCK.search(question) or rag_service.DEVANAGARI.search(question):
        return result("unsupported_request",
            "This workspace answers bounded English research and budget questions. Diagnosis, treatments and requests for private data require a different verified process.")
    crops=rag_service.words(question)&rag_service.CROPS
    if crops-{body.crop}:
        return result("insufficient_information","The question must match one selected crop.",missing=["A single matching crop"])
    if SCHEME.search(question):
        if body.options:
            return result("insufficient_information","Review schemes separately from activity costs.",
                          missing=["An agricultural question matching the proposed activity"])
        try:
            directory=rag_service.scheme_results(question,state,limit=2)
        except (HTTPException,SQLAlchemyError):
            directory=None
        if directory is None:
            return result("evidence_unavailable","The reviewed scheme directory is unavailable.")
        if not directory["schemes"]:
            return result("insufficient_evidence","The reviewed directory has no matching scheme in the selected geographic scope.")
        return result("reviewed_references","These directory entries require current official verification. Any benefit is outside the planning budget.",
                      schemes=directory["schemes"])

    terms=next(((expression,topic) for expression,topic in TOPICS if expression.search(question)),None)
    if terms is None:
        return result("insufficient_information","Select a crop and ask about a specific cultivation or resource question.",
                      missing=["A cultivation topic or resource question"])
    if not body.options:
        passages=lookup(question,body.crop,state,terms[1])
        if passages is None:
            return result("evidence_unavailable","The reviewed knowledge index is unavailable. Try again when it can be verified.")
        if not passages:
            return result("insufficient_evidence","The reviewed collection has no applicable passage for the question and filters.")
        return result("reviewed_references","These study excerpts describe research conditions. A budget check requires an eligible comparison and explicit cost and resource inputs.",
                      evidence=passages,missing=["An eligible research comparison with cost and resources"])

    places=rag_service.geographic_scope(question)
    places.update(match.group().casefold() for match in rag_service.REGION_RE.finditer(question))
    # The named study and its exact crop and state must match before costs are considered.
    options=[]
    unavailable=False
    unverified=False
    for proposal in body.options:
        crop,region,source,label,canonical_query=COMPARISONS[proposal.activity]
        aliases={region.casefold()}|({"raipur"} if region=="Chhattisgarh" else {"kota"})
        requested=bool(re.search(r"\bmulch\w*\b" if proposal.activity=="compare_mulch_materials"
                                 else r"\b(?:irrigat\w*|water\w*)\b",question,re.I))
        if not requested or body.crop!=crop or state is None or state.casefold()!=region.casefold() or places-aliases:
            unverified=True
            continue
        # Apply the existing retriever to the farmer's question before using an anchored comparison.
        # A relevant match to another question cannot substitute for applicable evidence here.
        topical=lookup(question,crop,state,"irrigation")
        if topical is None:
            unavailable=True
            continue
        if not topical:
            unverified=True
            continue
        passages=lookup(canonical_query,crop,state,"irrigation")
        if passages is None:
            unavailable=True
            continue
        reviewed=[hit for hit in passages if hit["citation"]["url"].rstrip("/").endswith("/"+source)]
        if not reviewed:
            unverified=True
            continue
        funding=constraint("budget_inr",proposal.cost_inr,budget)
        resources=resource_checks(proposal.resources,body.resources)
        options.append(BudgetOption(activity=proposal.activity,label=label,cost_inr=proposal.cost_inr,
            budget_feasibility=funding.status,resource_feasibility=summary_status(resources),
            checks=[funding,*resources],evidence=reviewed))
    if not options:
        if unavailable:
            return result("evidence_unavailable","The reviewed sources could not be verified.")
        return result("insufficient_evidence","No proposed comparison matches the reviewed evidence, crop, location and question.",
                      missing=["Applicable evidence for the requested crop, activity and study location"])
    missing=[row.resource for option in options for row in option.checks if row.status=="insufficient_information"]
    if unverified:
        missing.append("Applicable evidence for another proposed comparison")
    if unavailable:
        missing.append("A verified source for another proposed comparison")
    if any(option.budget_feasibility==option.resource_feasibility=="feasible" for option in options):
        return result("feasible_options","A reviewed comparison fits the entered budget and resources. Local suitability still requires review.",
                      options=options,missing=sorted(set(missing)))
    if any(all(row.status!="infeasible" for row in option.checks) for option in options):
        return result("insufficient_information","Provide the missing availability or requirement values to evaluate the reviewed comparison.",
                      options=options,missing=sorted(set(missing)))
    return result("infeasible_options","Every evidence-backed comparison shown exceeds at least one entered limit.",
                  options=options,missing=sorted(set(missing)))
