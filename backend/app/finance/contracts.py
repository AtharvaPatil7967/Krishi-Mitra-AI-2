"""Financial inputs retain their entered units and serialize decimals as strings."""
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, model_validator

from app.schemas.contracts import Contract

NonnegativeMoney = Annotated[Decimal, Field(ge=0, le=1_000_000_000, decimal_places=2)]
PositiveMoney = Annotated[Decimal, Field(gt=0, le=1_000_000_000, decimal_places=2)]
Quantity = Annotated[Decimal, Field(gt=0, le=1_000_000_000, decimal_places=6)]
NonnegativeQuantity = Annotated[Decimal, Field(ge=0, le=1_000_000_000, decimal_places=6)]
Percentage = Annotated[Decimal, Field(ge=0, le=100, decimal_places=2)]
Unit = Literal["kg", "quintal"]
Currency = Literal["INR"]
Category = Literal["seeds", "fertilizer", "crop_protection", "labour", "irrigation", "equipment",
                   "storage", "transportation", "market_charges", "other", "selling_other"]
SELLING_CATEGORIES = frozenset({"storage", "transportation", "market_charges", "selling_other"})
InventoryKind = Literal["harvest", "opening", "loss"]
TransactionKind = Literal["expense", "harvest", "opening", "loss", "sale", "payment"]
EventDate = Annotated[date, Field(ge=date(1900, 1, 1), le=date(2100, 12, 31))]
Notes = Annotated[str, Field(max_length=500)]
Reason = Annotated[str, Field(min_length=1, max_length=200)]
Revision = Annotated[int, Field(ge=1, le=2_147_483_646, strict=True)]


class FinancialRecord(Contract):
    id: UUID
    cycle_id: UUID
    recorded_at: datetime


class Submission(Contract):
    request_id: UUID


class FinancialReceipt(Contract):
    id: UUID
    revision: int = 1


class BudgetInput(Contract):
    allocated_inr: NonnegativeMoney
    estimated_future_inr: NonnegativeMoney | None = None
    alert_percent: int = Field(default=80, ge=1, le=100, strict=True)
    reason: Reason | None = None


class BudgetCommand(BudgetInput, Submission):
    expected_revision: int = Field(ge=0, le=2_147_483_646, strict=True)
    currency: Currency = "INR"


class BudgetVersion(BudgetInput, FinancialRecord):
    revision: int


class ExpenseInput(Contract):
    category: Category
    amount_inr: PositiveMoney
    occurred_on: EventDate
    paid_on: EventDate | None = None
    notes: Notes | None = None

    @model_validator(mode="after")
    def dates(self):
        if self.paid_on and self.paid_on < self.occurred_on:
            raise ValueError("Payment cannot precede the expense.")
        return self


class ExpenseCommand(ExpenseInput, Submission):
    currency: Currency = "INR"


class ExpenseCorrection(ExpenseCommand):
    expected_revision: Revision
    reason: Reason


class ExpenseReversal(Submission):
    expected_revision: Revision
    reason: Reason


class ExpenseRecord(ExpenseInput, FinancialRecord):
    revision: int
    action: Literal["created", "corrected", "reversed"]
    reason: str | None
    sale_id: UUID | None


class StockInput(Contract):
    kind: InventoryKind = "harvest"
    occurred_on: EventDate
    quantity: Quantity
    unit: Unit
    damaged: NonnegativeQuantity = Decimal(0)
    notes: Notes | None = None

    @model_validator(mode="after")
    def check_damage(self):
        if self.damaged > self.quantity or (self.damaged and self.kind != "harvest"):
            raise ValueError("Damaged quantity applies to harvests and cannot exceed the harvest.")
        return self


class StockCommand(StockInput, Submission):
    pass


class StockRecord(StockInput, FinancialRecord):
    quantity_kg: Decimal
    damaged_kg: Decimal
    saleable_kg: Decimal | None


class PaymentInput(Contract):
    occurred_on: EventDate
    amount_inr: PositiveMoney
    notes: Notes | None = None


class PaymentCommand(PaymentInput, Submission):
    currency: Currency = "INR"


class PaymentReversal(Submission):
    reason: Reason


class PaymentRecord(PaymentInput, FinancialRecord):
    sale_id: UUID
    reversed_at: datetime | None
    reversal_reason: str | None


class SaleInput(Contract):
    occurred_on: EventDate
    quantity: Quantity
    unit: Unit
    unit_price_inr: PositiveMoney
    price_unit: Unit
    buyer: str | None = Field(default=None, min_length=1, max_length=120)
    notes: Notes | None = None


class SaleCommand(SaleInput, Submission):
    transport_inr: NonnegativeMoney = Decimal(0)
    market_fees_inr: NonnegativeMoney = Decimal(0)
    other_selling_inr: NonnegativeMoney = Decimal(0)
    costs_paid_on: EventDate | None = None
    linked_expense_ids: list[UUID] = Field(default_factory=list, max_length=12)
    initial_payment: PaymentInput | None = None
    currency: Currency = "INR"

    @model_validator(mode="after")
    def check_costs(self):
        if len(set(self.linked_expense_ids)) != len(self.linked_expense_ids):
            raise ValueError("Each existing expense can be selected once.")
        if self.costs_paid_on and self.costs_paid_on < self.occurred_on:
            raise ValueError("Payment of a selling charge cannot precede the sale.")
        return self


class SaleRecord(SaleInput, FinancialRecord):
    quantity_kg: Decimal
    gross_inr: Decimal
    selling_costs_inr: Decimal
    transport_inr: Decimal
    market_fees_inr: Decimal
    other_selling_inr: Decimal
    paid_inr: Decimal
    outstanding_inr: Decimal
    payment_status: Literal["pending", "partial", "paid"]
    price_provenance: Literal["farmer_reported"] = "farmer_reported"


class InventorySummary(Contract):
    harvested_kg: Decimal
    damaged_kg: Decimal
    saleable_harvest_kg: Decimal
    opening_kg: Decimal
    loss_kg: Decimal
    sold_kg: Decimal
    available_kg: Decimal


class CategoryTotal(Contract):
    category: Category
    recorded_inr: Decimal
    paid_inr: Decimal


class BudgetSummary(Contract):
    original: BudgetVersion | None
    current: BudgetVersion | None
    recorded_expenditure_inr: Decimal
    remaining_inr: Decimal | None
    utilization_percent: Decimal | None
    exceeded: bool


class RecordedTotals(Contract):
    expense_count: int
    sale_count: int
    cultivation_expenses_inr: Decimal
    selling_expenses_inr: Decimal
    recorded_expenses_inr: Decimal
    paid_expenses_inr: Decimal
    gross_sales_inr: Decimal
    net_sales_inr: Decimal
    recorded_profit_inr: Decimal
    payments_received_inr: Decimal
    outstanding_inr: Decimal
    recorded_cash_flow_inr: Decimal


class CycleFinanceSummary(Contract):
    cycle_id: UUID
    budget: BudgetSummary
    inventory: InventorySummary
    totals: RecordedTotals
    category_totals: list[CategoryTotal]
    roi_percent: Decimal | None
    cost_per_saleable_kg_inr: Decimal | None
    break_even_inr_per_kg: Decimal | None
    unrecovered_cost_inr: Decimal
    break_even_remaining_inr_per_kg: Decimal | None
    alerts: list[Literal["no_budget", "no_expenses", "budget_near", "budget_exceeded", "payment_pending"]]
    interpretation: Literal["interim_recorded_totals"] = "interim_recorded_totals"
    currency: Currency = "INR"


class FarmFinanceSummary(Contract):
    farm_id: UUID
    cycle_count: int
    totals: RecordedTotals
    currency: Currency = "INR"


class FinancialTransaction(Contract):
    id: UUID
    kind: TransactionKind
    occurred_on: date
    amount_inr: Decimal | None
    quantity_kg: Decimal | None
    category: Category | None
    reversed: bool
    sale_id: UUID | None


class FinancialContext(Contract):
    cycle_id: UUID
    budget_inr: Decimal | None
    recorded_expenses_inr: Decimal
    remaining_budget_inr: Decimal | None
    recorded_sales_inr: Decimal
    available_inventory_kg: Decimal
    outstanding_inr: Decimal
    unrecovered_cost_inr: Decimal
    break_even_remaining_inr_per_kg: Decimal | None
    basis: Literal["recorded_costs_and_gross_sales_remaining_inventory"] = "recorded_costs_and_gross_sales_remaining_inventory"
    provenance: Literal["derived_from_farmer_reported_records"] = "derived_from_farmer_reported_records"
    currency: Currency = "INR"


class ProfitabilityInput(Contract):
    cultivation_inr: NonnegativeMoney
    expected_quantity: NonnegativeQuantity
    quantity_unit: Unit
    assumed_price_inr: NonnegativeMoney
    price_unit: Unit
    selling_inr: NonnegativeMoney = Decimal(0)
    storage_inr: NonnegativeMoney = Decimal(0)
    quantity_loss_percent: Percentage = Decimal(0)
    recovery_additional_inr: NonnegativeMoney = Decimal(0)


class ScenarioPoint(Contract):
    saleable_kg: Decimal
    revenue_inr: Decimal
    cost_inr: Decimal
    profit_inr: Decimal
    roi_percent: Decimal | None
    break_even_inr_per_price_unit: Decimal | None


class FinancialSensitivity(Contract):
    factor: Literal["price", "yield", "cost"]
    change_percent: Literal[-10, 10]
    result: ScenarioPoint


class ProfitabilityResult(Contract):
    source: Literal["farmer_entered_scenario"] = "farmer_entered_scenario"
    currency: Currency = "INR"
    assumptions: ProfitabilityInput
    estimate: ScenarioPoint
    sensitivity: list[FinancialSensitivity]
    recovery_required_inr: Decimal
    recovery_inventory_kg: Decimal
    recovery_price_inr_per_price_unit: Decimal | None
