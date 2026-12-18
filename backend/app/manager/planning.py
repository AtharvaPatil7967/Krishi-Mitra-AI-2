"""Render proposed reviews from validated facts and explicit gaps."""
from datetime import UTC, datetime

from app.manager.contracts import Activity, WorkflowResult
from app.farm.service import today

NAMES={
    "farm":"farm context","finance":"recorded finances","market":"archived mandi prices","selling":"selling assumptions",
    "cultivation":"cultivation assumptions","budget":"budget-aware evidence","knowledge":"agricultural research",
    "schemes":"scheme references","health":"crop observations",
}
FOLLOW_UP={
    "farm":"Check the selected farm, plot or crop cycle.",
    "finance":"Check your selection or the availability of the financial ledger.",
    "market":"Verify the exact market series, date and source status.",
    "selling":"Confirm the available quantity, costs, payment dates and selling price assumptions.",
    "cultivation":"Confirm the season, land, costs, yield and resource inputs.",
    "budget":"Review the location, available resources, and proposed activity with local evidence.",
    "knowledge":"Identify the crop and an applicable, reviewed source for this location.",
    "schemes":"Check the programme with its responsible department.",
    "health":"Record the crop stage and seek an appropriate local diagnosis when needed.",
}


def activities_for(findings,context):
    proposals=[]
    cycle=context.farm.cycle_id if context.farm else None

    def push(tool,title,reason,category="information",priority="review",*,amount=None,timing="When you review this plan.",
             date=None,missing=(),limit="This is an unsaved review activity."):
        proposals.append(Activity(title=title,reason=reason,category=category,priority=priority,source_tool=tool,
            cycle_id=cycle,financial_amount_inr=amount,review_timing=timing,review_by=date,
            prerequisites=list(missing),limitation=limit))

    for item in findings:
        name, output=item.tool,item.result
        if item.status!="ok":
            if item.status!="cancelled":
                push(name,"Review "+NAMES[name],item.detail,"evidence_gap" if name in ("knowledge","budget","schemes") else "information",
                     "before_decision" if item.status=="conflict" else "review",missing=[FOLLOW_UP[name]])
            continue
        if name=="finance":
            if output.remaining_budget_inr is None:
                push(name,"Confirm available budget","No seasonal budget has been recorded.",category="financial",
                     missing=["A farmer-confirmed available budget"])
            else:
                remaining=output.remaining_budget_inr
                push(name,"Review budget utilization","Recorded remaining budget is below zero." if remaining<0 else
                    "Compare the recorded remaining budget with your next planned expenses.","financial",
                    "before_decision" if remaining<0 else "review",amount=remaining,
                    timing="Before committing additional spending.",
                    limit="The ledger budget balance does not include outstanding buyer payments as new cash.")
            if output.outstanding_inr>0:
                push(name,"Review outstanding buyer payments","The ledger shows a balance buyers still owe.","financial",
                     amount=output.outstanding_inr,limit="The recorded balance has no verified payment deadline here.")
            if output.available_kg>0:
                push(name,"Check available inventory",f"The ledger derives {output.available_kg.normalize():f} kg available from recorded stock and sales.",
                     "financial",timing="Before planning a sale.")
        if name=="farm":
            expected=output.expected_harvest_date
            if expected and expected>=today() and output.cycle_status in ("active","planned"):
                push(name,"Review recorded harvest date","The selected crop cycle has a farmer-entered expected harvest date.",
                    date=expected,timing="Use the recorded expected harvest date for your review.",
                    limit="This is a recorded planning date. Actual harvest timing depends on the crop.")
            else:
                push(name,"Review the selected farm and crop","Farm details are drawn from the records you selected.")
        if name=="market":
            push(name,"Review the dated mandi records","The archive shows past prices for the exact series.","information",
                 timing="Before entering a selling assumption.",limit="Archive records are historical. Official publications and future prices have separate availability gates.")
        if name=="selling":
            if output.status=="infeasible":
                push(name,"Review unsatisfied selling constraints",output.explanation,"financial","before_decision")
            elif output.status=="timed_out":
                push(name,"Review the time-limited selling calculation",output.explanation,"financial",
                     amount=output.plan.totals.net_inr if output.plan else None,limit="Search stopped at its limit. Optimality remains unverified.")
            elif output.plan:
                push(name,"Compare proceeds and cash dates","Review allocated lots, expected payment dates and cash by your deadline.",
                     "financial",amount=output.plan.totals.cash_by_deadline_inr,timing="Before choosing a destination.",
                     limit="The cash amount uses the scenario's buyer payment and cost assumptions.")
        if name=="cultivation":
            push(name,"Compare crop budgets and resources","Review projected profit separately from budget fit, land, labour, water and storage.",
                 "financial",timing="Before committing land or money.",limit="Local agronomic suitability requires review.")
        if name=="budget":
            push(name,"Review evidence and activity costs",output.explanation,"evidence_gap" if not output.options else "expert_review",
                 missing=output.missing,limit="Only the approved studies and user-entered costs inform this check.")
        if name=="knowledge":
            push(name,"Read the approved study excerpts","The matched passages describe documented study conditions.",
                 "expert_review",limit="Check location, crop and study conditions with a local adviser.")
        if name=="schemes":
            push(name,"Review official scheme information","Check the reviewed references and current department requirements.",
                 "information",limit="Personal eligibility, funding and application windows require confirmation by the department.")
        if name=="health":
            push(name,"Review the recorded crop stage",f"The farmer-reported stage is {output.recorded_stage}.",
                 "expert_review",limit="The leaf-screening model is research-only. Seek local review for symptoms or treatment decisions.")
    order={"before_decision":0,"review":1,"information":2}
    return sorted(proposals,key=lambda item:order[item.priority])


def result(context,findings,terminal=None):
    states={item.status for item in findings}
    if terminal:
        status, explanation=terminal
    elif "conflict" in states:
        status,explanation="review_required","Some records or assumptions conflict. Review the flagged checks before using the preview."
    elif states=={"ok"}:
        status,explanation="complete","Your review was prepared from the available selected information."
    elif "ok" in states or any(item.tool=="market" and item.result for item in findings):
        status,explanation="partial","Some checks finished. Review their results and fill in the remaining information."
    elif states=={"timed_out"}:
        status,explanation="timed_out","The services reached their response time limits."
    elif states and states<={"unavailable","timed_out"}:
        status,explanation="unavailable","The selected services could not finish this review."
    elif states=={"no_evidence"}:
        status,explanation="abstained","The reviewed sources do not support this request."
    else:
        status,explanation="needs_information","Choose what to review and supply the missing farm, resource or pricing information."
    return WorkflowResult(status=status,explanation=explanation,as_of=datetime.now(UTC),
        activities=activities_for(findings,context),tools=findings)
