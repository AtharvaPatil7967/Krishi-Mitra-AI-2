"""Authenticated My Farm financial endpoints."""
from contextlib import contextmanager
from datetime import date
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.farm.auth import connection, mutation
from app.farm.service import owned
from app.finance import service
from app.finance.calculations import calculate_scenario
from app.finance.contracts import (
    BudgetCommand, BudgetVersion, Category, CycleFinanceSummary, ExpenseCommand, ExpenseCorrection, ExpenseRecord,
    ExpenseReversal, FarmFinanceSummary, FinancialContext, FinancialReceipt, FinancialTransaction, InventorySummary,
    PaymentCommand, PaymentRecord, PaymentReversal, ProfitabilityInput, ProfitabilityResult, SaleCommand, SaleRecord,
    StockCommand, StockRecord, TransactionKind,
)

router = APIRouter(prefix="/api/v1/farm", tags=["Farm finances"])
CYCLE = "/cycles/{cycle_id}/finance"
MUTATION = [Depends(mutation)]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0, le=100000)]


@contextmanager
def read_cycle(request, cycle_id):
    with connection(request, snapshot=True) as db:
        owned(db, "cycles", cycle_id)
        yield db


def command(request, cycle, operation, item, handler, key=None):
    with connection(request) as db:
        return service.write(db, cycle, operation, item, handler, key)


def check_range(start, end):
    if start and end and start > end:
        raise HTTPException(422, "The end date must be on or after the start date.")


@router.get(CYCLE + "/budget", response_model=list[BudgetVersion])
def budget_history(request: Request, cycle_id: UUID, limit: Limit = 30, offset: Offset = 0):
    with read_cycle(request, cycle_id) as db:
        return service.budget_versions(db, cycle_id, limit, offset)


@router.post(CYCLE + "/budget", response_model=FinancialReceipt, dependencies=MUTATION)
def revise_budget(request: Request, cycle_id: UUID, item: BudgetCommand):
    return command(request, cycle_id, "budget", item, service.save_budget)


@router.get(CYCLE + "/expenses", response_model=list[ExpenseRecord])
def expenses(request: Request, cycle_id: UUID, category: Category | None = None,
             from_on: date | None = None, to_on: date | None = None, limit: Limit = 30, offset: Offset = 0):
    with read_cycle(request, cycle_id) as db:
        check_range(from_on, to_on)
        return service.expenses(db, cycle_id, category, from_on, to_on, limit, offset)


@router.post(CYCLE + "/expenses", response_model=FinancialReceipt, dependencies=MUTATION)
def add_expense(request: Request, cycle_id: UUID, item: ExpenseCommand):
    return command(request, cycle_id, "expense", item, service.add_expense)


@router.get(CYCLE + "/expenses/{expense_id}", response_model=ExpenseRecord)
def expense(request: Request, cycle_id: UUID, expense_id: UUID):
    with read_cycle(request, cycle_id) as db:
        return service.expense(db, cycle_id, expense_id)


@router.put(CYCLE + "/expenses/{expense_id}", response_model=FinancialReceipt, dependencies=MUTATION)
def correct_expense(request: Request, cycle_id: UUID, expense_id: UUID, item: ExpenseCorrection):
    return command(request, cycle_id, "correct_expense", item, service.correct_expense, expense_id)


@router.post(CYCLE + "/expenses/{expense_id}/reverse", response_model=FinancialReceipt, dependencies=MUTATION)
def reverse_expense(request: Request, cycle_id: UUID, expense_id: UUID, item: ExpenseReversal):
    return command(request, cycle_id, "reverse_expense", item, service.reverse_expense, expense_id)


@router.get(CYCLE + "/expenses/{expense_id}/history", response_model=list[ExpenseRecord])
def expense_history(request: Request, cycle_id: UUID, expense_id: UUID, limit: Limit = 30, offset: Offset = 0):
    with read_cycle(request, cycle_id) as db:
        return service.expense_history(db, cycle_id, expense_id, limit, offset)


@router.get(CYCLE + "/harvests", response_model=list[StockRecord])
def harvests(request: Request, cycle_id: UUID, limit: Limit = 30, offset: Offset = 0):
    with read_cycle(request, cycle_id) as db:
        return service.stock_records(db, cycle_id, limit, offset)


@router.post(CYCLE + "/harvests", response_model=FinancialReceipt, dependencies=MUTATION)
def record_stock(request: Request, cycle_id: UUID, item: StockCommand):
    return command(request, cycle_id, "stock", item, service.add_stock)


@router.get(CYCLE + "/inventory", response_model=InventorySummary)
def inventory(request: Request, cycle_id: UUID):
    with read_cycle(request, cycle_id) as db:
        return service.inventory(db, cycle_id)


@router.get(CYCLE + "/sales", response_model=list[SaleRecord])
def sales(request: Request, cycle_id: UUID, limit: Limit = 30, offset: Offset = 0):
    with read_cycle(request, cycle_id) as db:
        return service.sales(db, cycle_id, limit, offset)


@router.post(CYCLE + "/sales", response_model=FinancialReceipt, dependencies=MUTATION)
def record_sale(request: Request, cycle_id: UUID, item: SaleCommand):
    return command(request, cycle_id, "sale", item, service.add_sale)


@router.get(CYCLE + "/sales/{sale_id}/payments", response_model=list[PaymentRecord])
def payments(request: Request, cycle_id: UUID, sale_id: UUID, limit: Limit = 30, offset: Offset = 0):
    with read_cycle(request, cycle_id) as db:
        return service.payment_records(db, cycle_id, sale_id, limit, offset)


@router.post(CYCLE + "/sales/{sale_id}/payments", response_model=FinancialReceipt, dependencies=MUTATION)
def receive_payment(request: Request, cycle_id: UUID, sale_id: UUID, item: PaymentCommand):
    return command(request, cycle_id, "payment", item, service.add_payment, sale_id)


@router.post(CYCLE + "/payments/{payment_id}/reverse", response_model=FinancialReceipt, dependencies=MUTATION)
def reverse_payment(request: Request, cycle_id: UUID, payment_id: UUID, item: PaymentReversal):
    return command(request, cycle_id, "reverse_payment", item, service.reverse_payment, payment_id)


@router.get(CYCLE + "/transactions", response_model=list[FinancialTransaction])
def transactions(request: Request, cycle_id: UUID, kind: TransactionKind | None = None,
                 from_on: date | None = None, to_on: date | None = None, limit: Limit = 30, offset: Offset = 0):
    with read_cycle(request, cycle_id) as db:
        check_range(from_on, to_on)
        return service.transactions(db, cycle_id, kind, from_on, to_on, limit, offset)


@router.get(CYCLE + "/summary", response_model=CycleFinanceSummary)
def summary(request: Request, cycle_id: UUID):
    with read_cycle(request, cycle_id) as db:
        return service.summary(db, cycle_id)


@router.get(CYCLE + "/context", response_model=FinancialContext)
def financial_context(request: Request, cycle_id: UUID):
    with read_cycle(request, cycle_id) as db:
        return service.context(db, cycle_id)


@router.post(CYCLE + "/scenario", response_model=ProfitabilityResult, dependencies=MUTATION)
def scenario(request: Request, cycle_id: UUID, item: ProfitabilityInput):
    with read_cycle(request, cycle_id) as db:
        result = service.summary(db, cycle_id)
        unrecovered = result.totals.recorded_expenses_inr - result.totals.gross_sales_inr
        return calculate_scenario(item, result.inventory.available_kg, unrecovered)


@router.get("/farms/{farm_id}/finance/summary", response_model=FarmFinanceSummary)
def farm_summary(request: Request, farm_id: UUID):
    with connection(request, snapshot=True) as db:
        return service.farm_summary(db, farm_id)
