"""Persist the ledger under the existing session owner and cycle write lock."""
from hashlib import sha256
import json
from uuid import uuid4

from fastapi import HTTPException

from app.farm.auth import sql
from app.farm.service import editable, one, owned, public, today
from app.finance.calculations import KG_PER_UNIT, ZERO, price_to_recover, ratio, rounded
from app.finance.contracts import (
    BudgetSummary, CycleFinanceSummary, FarmFinanceSummary, FinancialContext,
    FinancialReceipt, InventorySummary, RecordedTotals, SELLING_CATEGORIES,
)

STOCK_MOVEMENTS = """
    SELECT occurred_on, CASE WHEN kind='loss' THEN -quantity_kg ELSE quantity_kg-damaged_kg END AS delta
    FROM farm_finance.inventory_events WHERE cycle_id=:cycle
    UNION ALL
    SELECT occurred_on, -quantity_kg FROM farm_finance.sales WHERE cycle_id=:cycle
"""
PAYMENTS = """
    FROM farm_finance.payments p
    LEFT JOIN farm_finance.payment_reversals r
        ON (r.owner_id,r.cycle_id,r.payment_id)=(p.owner_id,p.cycle_id,p.id)
"""
EXPENSE_FIELDS = ("category", "amount_inr", "occurred_on", "paid_on", "notes")
COST_INPUTS = {"transportation":"transport_inr", "market_charges":"market_fees_inr", "selling_other":"other_selling_inr"}


def fields(item, keys):
    return {key: getattr(item, key) for key in keys}


def read_rows(result):
    return [public(row) for row in result.mappings()]


def missing():
    return HTTPException(404, "Financial record was not found.")


def dates(*days):
    if any(day and day > today() for day in days):
        raise HTTPException(422, "Record actual events on or before today in India.")


def write(db, cycle_id, operation, item, apply, record_id=None):
    cycle = owned(db, "cycles", cycle_id, lock=True)
    data = item.model_dump(mode="json", exclude={"request_id"})
    body = json.dumps([operation, str(record_id), data], sort_keys=True, separators=(",", ":"))
    fingerprint = sha256(body.encode()).hexdigest()
    receipt = sql(db, """SELECT fingerprint,record_id,revision FROM farm_finance.receipts
        WHERE cycle_id=:cycle AND request_id=:request""", cycle=cycle_id, request=item.request_id).mappings().first()
    if receipt:
        if receipt["fingerprint"] != fingerprint:
            raise HTTPException(409, "This request was already used for a different change.")
        return FinancialReceipt(id=receipt["record_id"], revision=receipt["revision"])
    editable(cycle)
    result = apply(db, cycle, item, record_id)
    sql(db, """INSERT INTO farm_finance.receipts(cycle_id,request_id,fingerprint,record_id,revision)
        VALUES(:cycle,:request,:fingerprint,:id,:revision)""", cycle=cycle_id, request=item.request_id,
        fingerprint=fingerprint, id=result.id, revision=result.revision)
    return result


def budget_versions(db, cycle, limit, offset):
    return read_rows(sql(db, """SELECT * FROM farm_finance.budget_versions WHERE cycle_id=:cycle
        ORDER BY revision DESC LIMIT :limit OFFSET :offset""", cycle=cycle, limit=limit, offset=offset))


def save_budget(db, cycle, item, _):
    current = budget_versions(db, cycle["id"], 1, 0)
    previous = current[0]["revision"] if current else 0
    if item.expected_revision != previous:
        raise HTTPException(409, "The budget changed. Refresh before saving another revision.")
    result = FinancialReceipt(id=uuid4(), revision=previous + 1)
    sql(db, """INSERT INTO farm_finance.budget_versions
        (cycle_id,id,revision,allocated_inr,estimated_future_inr,alert_percent,reason)
        VALUES(:cycle,:id,:revision,:allocated_inr,:estimated_future_inr,:alert_percent,:reason)""",
        cycle=cycle["id"], **result.model_dump(),
        **fields(item, ("allocated_inr", "estimated_future_inr", "alert_percent", "reason")))
    return result


def expense(db, cycle, key):
    row = sql(db, """SELECT * FROM farm_finance.expense_latest WHERE cycle_id=:cycle AND id=:id""",
              cycle=cycle, id=key).mappings().first()
    if not row:
        raise missing()
    return public(row)


def expense_history(db, cycle, key, limit, offset):
    expense(db, cycle, key)
    return read_rows(sql(db, """SELECT * FROM farm_finance.expenses WHERE cycle_id=:cycle AND id=:id
        ORDER BY revision DESC LIMIT :limit OFFSET :offset""", cycle=cycle, id=key, limit=limit, offset=offset))


def expenses(db, cycle, category, from_on, to_on, limit, offset):
    return read_rows(sql(db, """SELECT * FROM farm_finance.expense_latest WHERE cycle_id=:cycle
        AND (CAST(:category AS text) IS NULL OR category=:category)
        AND (CAST(:from_on AS date) IS NULL OR occurred_on>=:from_on)
        AND (CAST(:to_on AS date) IS NULL OR occurred_on<=:to_on)
        ORDER BY occurred_on DESC,id LIMIT :limit OFFSET :offset""", cycle=cycle, category=category,
        from_on=from_on, to_on=to_on, limit=limit, offset=offset))


def insert_expense(db, cycle, key, data, *, revision=1, action="created", reason=None, sale_id=None):
    sql(db, """INSERT INTO farm_finance.expenses
        (cycle_id,id,revision,action,category,amount_inr,occurred_on,paid_on,notes,reason,sale_id)
        VALUES(:cycle,:id,:revision,:action,:category,:amount_inr,:occurred_on,:paid_on,:notes,:reason,:sale_id)""",
        cycle=cycle, id=key, revision=revision, action=action, reason=reason, sale_id=sale_id, **data)
    return FinancialReceipt(id=key, revision=revision)


def add_expense(db, cycle, item, _):
    dates(item.occurred_on, item.paid_on)
    return insert_expense(db, cycle["id"], uuid4(), fields(item, EXPENSE_FIELDS))


def current_expense(db, cycle, key, revision):
    current = expense(db, cycle, key)
    if current["action"] == "reversed" or current["revision"] != revision:
        raise HTTPException(409, "This expense was reversed or changed. Refresh the ledger.")
    return current


def correct_expense(db, cycle, item, key):
    current = current_expense(db, cycle["id"], key, item.expected_revision)
    dates(item.occurred_on, item.paid_on)
    if current["sale_id"] and item.category not in SELLING_CATEGORIES:
        raise HTTPException(422, "A linked sale cost must remain in a selling category.")
    return insert_expense(db, cycle["id"], key, fields(item, EXPENSE_FIELDS), revision=current["revision"] + 1,
                          action="corrected", reason=item.reason, sale_id=current["sale_id"])


def reverse_expense(db, cycle, item, key):
    current = current_expense(db, cycle["id"], key, item.expected_revision)
    return insert_expense(db, cycle["id"], key, {name:current[name] for name in EXPENSE_FIELDS},
                          revision=current["revision"] + 1, action="reversed", reason=item.reason, sale_id=current["sale_id"])


def check_stock_date(cycle, day):
    dates(day)
    if cycle["status"] == "planned" or day < cycle["sowing_date"]:
        raise HTTPException(422, "Record stock events or sales on or after sowing in an active or completed cycle.")


def check_stock(db, cycle, day, required):
    # Backdating a sale or loss must preserve inventory at every later day, too.
    minimum = sql(db, f"""WITH movements AS (
        {STOCK_MOVEMENTS} UNION ALL SELECT CAST(:day AS date), 0
    ), daily AS (
        SELECT occurred_on,sum(delta) AS delta FROM movements GROUP BY occurred_on
    ), balances AS (
        SELECT occurred_on,sum(delta) OVER (ORDER BY occurred_on) AS balance FROM daily
    ) SELECT min(balance) FROM balances WHERE occurred_on>=:day""", cycle=cycle, day=day).scalar_one()
    if required > minimum:
        raise HTTPException(409, "This quantity exceeds recorded inventory on the selected date or a later date.")


def add_stock(db, cycle, item, _):
    key = cycle["id"]
    check_stock_date(cycle, item.occurred_on)
    if item.kind == "opening" and sql(db, f"SELECT EXISTS ({STOCK_MOVEMENTS})", cycle=key).scalar_one():
        raise HTTPException(409, "Opening inventory must be entered before recording other stock or sales.")
    if item.kind == "loss":
        check_stock(db, key, item.occurred_on, item.quantity * KG_PER_UNIT[item.unit])
    result = FinancialReceipt(id=uuid4())
    sql(db, """INSERT INTO farm_finance.inventory_events(cycle_id,id,kind,occurred_on,quantity,unit,damaged,notes)
        VALUES(:cycle,:id,:kind,:occurred_on,:quantity,:unit,:damaged,:notes)""", cycle=key, id=result.id,
        **fields(item, ("kind", "occurred_on", "quantity", "unit", "damaged", "notes")))
    return result


def stock_records(db, cycle, limit, offset):
    return read_rows(sql(db, """SELECT *,CASE WHEN kind='harvest' THEN quantity_kg-damaged_kg END AS saleable_kg
        FROM farm_finance.inventory_events WHERE cycle_id=:cycle
        ORDER BY occurred_on DESC,id LIMIT :limit OFFSET :offset""", cycle=cycle, limit=limit, offset=offset))


def inventory(db, cycle):
    row = sql(db, """SELECT
        coalesce(sum(quantity_kg) FILTER(WHERE kind='harvest'),0) AS harvested_kg,
        coalesce(sum(damaged_kg),0) AS damaged_kg,
        coalesce(sum(quantity_kg) FILTER(WHERE kind='opening'),0) AS opening_kg,
        coalesce(sum(quantity_kg) FILTER(WHERE kind='loss'),0) AS loss_kg,
        (SELECT coalesce(sum(quantity_kg),0) FROM farm_finance.sales WHERE cycle_id=:cycle) AS sold_kg
        FROM farm_finance.inventory_events WHERE cycle_id=:cycle""", cycle=cycle).mappings().one()
    saleable = row["harvested_kg"] - row["damaged_kg"]
    return InventorySummary(**row, saleable_harvest_kg=saleable,
                            available_kg=saleable + row["opening_kg"] - row["loss_kg"] - row["sold_kg"])


def sale(db, cycle, key):
    row = sql(db, "SELECT * FROM farm_finance.sales WHERE cycle_id=:cycle AND id=:id", cycle=cycle, id=key).mappings().first()
    if not row:
        raise missing()
    return public(row)


def payment_total(db, cycle, sale_id):
    return sql(db, f"""SELECT coalesce(sum(p.amount_inr),0) {PAYMENTS}
        WHERE p.cycle_id=:cycle AND p.sale_id=:sale AND r.payment_id IS NULL""", cycle=cycle, sale=sale_id).scalar_one()


def insert_payment(db, cycle, sale_record, item):
    dates(item.occurred_on)
    if item.occurred_on < sale_record["occurred_on"]:
        raise HTTPException(422, "A sale payment cannot precede the sale.")
    if item.amount_inr + payment_total(db, cycle, sale_record["id"]) > sale_record["gross_inr"]:
        raise HTTPException(409, "Payment exceeds the unpaid amount for this sale.")
    result = FinancialReceipt(id=uuid4())
    sql(db, """INSERT INTO farm_finance.payments(cycle_id,id,sale_id,occurred_on,amount_inr,notes)
        VALUES(:cycle,:id,:sale,:occurred_on,:amount_inr,:notes)""", cycle=cycle, id=result.id, sale=sale_record["id"],
        **fields(item, ("occurred_on", "amount_inr", "notes")))
    return result


def add_payment(db, cycle, item, sale_id):
    return insert_payment(db, cycle["id"], sale(db, cycle["id"], sale_id), item)


def payment_records(db, cycle, sale_id, limit, offset):
    sale(db, cycle, sale_id)
    return read_rows(sql(db, f"""SELECT p.*,r.recorded_at AS reversed_at,r.reason AS reversal_reason {PAYMENTS}
        WHERE p.cycle_id=:cycle AND p.sale_id=:sale ORDER BY p.occurred_on DESC,p.id LIMIT :limit OFFSET :offset""",
        cycle=cycle, sale=sale_id, limit=limit, offset=offset))


def reverse_payment(db, cycle, item, key):
    existing = sql(db, f"""SELECT p.id,r.payment_id AS reversed {PAYMENTS}
        WHERE p.cycle_id=:cycle AND p.id=:id""", cycle=cycle["id"], id=key).mappings().first()
    if not existing:
        raise missing()
    if existing["reversed"]:
        raise HTTPException(409, "This payment has already been reversed.")
    sql(db, """INSERT INTO farm_finance.payment_reversals(cycle_id,payment_id,reason)
        VALUES(:cycle,:id,:reason)""", cycle=cycle["id"], id=key, reason=item.reason)
    return FinancialReceipt(id=key, revision=2)


def add_sale(db, cycle, item, _):
    key = cycle["id"]
    check_stock_date(cycle, item.occurred_on)
    dates(item.costs_paid_on)
    quantity_kg = item.quantity * KG_PER_UNIT[item.unit]
    if not rounded(quantity_kg * item.unit_price_inr / KG_PER_UNIT[item.price_unit]):
        raise HTTPException(422, "The sale must have a gross amount of at least one paisa.")
    check_stock(db, key, item.occurred_on, quantity_kg)
    linked = [expense(db, key, item_id) for item_id in item.linked_expense_ids]
    if any(row["action"] == "reversed" or row["sale_id"] is not None or row["category"] not in SELLING_CATEGORIES for row in linked):
        raise HTTPException(409, "Select unlinked, current selling expenses.")
    if any(row["category"] == category and getattr(item, value) for row in linked for category, value in COST_INPUTS.items()):
        raise HTTPException(422, "For a single cost category, enter a new charge or link existing expenses.")
    result = FinancialReceipt(id=uuid4())
    row = one(sql(db, """INSERT INTO farm_finance.sales
        (cycle_id,id,occurred_on,quantity,unit,unit_price_inr,price_unit,buyer,notes)
        VALUES(:cycle,:id,:occurred_on,:quantity,:unit,:unit_price_inr,:price_unit,:buyer,:notes) RETURNING *""",
        cycle=key, id=result.id, **fields(item, ("occurred_on","quantity","unit","unit_price_inr","price_unit","buyer","notes"))))
    for category, field in COST_INPUTS.items():
        amount = getattr(item, field)
        if amount:
            insert_expense(db, key, uuid4(), dict(category=category,amount_inr=amount,occurred_on=item.occurred_on,
                                                  paid_on=item.costs_paid_on,notes=None), sale_id=result.id)
    for current in linked:
        insert_expense(db, key, current["id"], {name:current[name] for name in EXPENSE_FIELDS},
                       revision=current["revision"]+1, action="corrected", reason="Linked to sale", sale_id=result.id)
    if item.initial_payment:
        insert_payment(db, key, row, item.initial_payment)
    return result


def sales(db, cycle, limit, offset):
    return read_rows(sql(db, f"""WITH page AS (
        SELECT * FROM farm_finance.sales WHERE cycle_id=:cycle ORDER BY occurred_on DESC,id LIMIT :limit OFFSET :offset
    ), charges AS (
        SELECT sale_id,coalesce(sum(amount_inr),0) AS selling_costs_inr,
            coalesce(sum(amount_inr) FILTER(WHERE category='transportation'),0) AS transport_inr,
            coalesce(sum(amount_inr) FILTER(WHERE category='market_charges'),0) AS market_fees_inr,
            coalesce(sum(amount_inr) FILTER(WHERE category IN ('storage','selling_other')),0) AS other_selling_inr
        FROM farm_finance.expense_latest WHERE cycle_id=:cycle AND action<>'reversed' AND sale_id IN (SELECT id FROM page)
        GROUP BY sale_id
    ), receipts AS (
        SELECT p.sale_id,sum(p.amount_inr) AS paid_inr {PAYMENTS}
        WHERE p.cycle_id=:cycle AND r.payment_id IS NULL AND p.sale_id IN (SELECT id FROM page) GROUP BY p.sale_id
    )
    SELECT page.*, coalesce(c.selling_costs_inr,0) AS selling_costs_inr,
        coalesce(c.transport_inr,0) AS transport_inr,coalesce(c.market_fees_inr,0) AS market_fees_inr,
        coalesce(c.other_selling_inr,0) AS other_selling_inr,
        coalesce(r.paid_inr,0) AS paid_inr, gross_inr-coalesce(r.paid_inr,0) AS outstanding_inr,
        CASE WHEN r.paid_inr=gross_inr THEN 'paid' WHEN r.paid_inr>0 THEN 'partial' ELSE 'pending' END AS payment_status
    FROM page LEFT JOIN charges c ON c.sale_id=page.id LEFT JOIN receipts r ON r.sale_id=page.id ORDER BY occurred_on DESC,id""",
        cycle=cycle, limit=limit, offset=offset))


def transactions(db, cycle, kind, from_on, to_on, limit, offset):
    return read_rows(sql(db, f"""WITH transactions AS (
        SELECT id,'expense' AS kind,occurred_on,amount_inr,NULL::numeric AS quantity_kg,category,
            action='reversed' AS reversed,sale_id FROM farm_finance.expense_latest WHERE cycle_id=:cycle
        UNION ALL SELECT id,kind,occurred_on,NULL,quantity_kg,NULL,false,NULL
            FROM farm_finance.inventory_events WHERE cycle_id=:cycle
        UNION ALL SELECT id,'sale',occurred_on,gross_inr,quantity_kg,NULL,false,NULL
            FROM farm_finance.sales WHERE cycle_id=:cycle
        UNION ALL SELECT p.id,'payment',p.occurred_on,p.amount_inr,NULL,NULL,r.payment_id IS NOT NULL,p.sale_id
            {PAYMENTS} WHERE p.cycle_id=:cycle
    ) SELECT * FROM transactions WHERE (CAST(:kind AS text) IS NULL OR kind=:kind)
        AND (CAST(:from_on AS date) IS NULL OR occurred_on>=:from_on)
        AND (CAST(:to_on AS date) IS NULL OR occurred_on<=:to_on)
        ORDER BY occurred_on DESC,kind,id LIMIT :limit OFFSET :offset""", cycle=cycle, kind=kind,
        from_on=from_on, to_on=to_on, limit=limit, offset=offset))


def rollup(db, key, *, farm=False):
    scope = """SELECT c.id FROM farm_state.cycles c JOIN farm_state.plots p
               ON (c.owner_id,c.plot_id)=(p.owner_id,p.id) WHERE p.farm_id=:key""" if farm else "SELECT CAST(:key AS uuid) AS id"
    row = sql(db, f"""WITH scope AS ({scope}), current_expenses AS (
        SELECT * FROM farm_finance.expense_latest WHERE cycle_id IN (SELECT id FROM scope) AND action<>'reversed'
    )
    SELECT (SELECT count(*) FROM scope) AS cycle_count,
        count(*) AS expense_count,
        coalesce(sum(amount_inr) FILTER(WHERE category IN ('storage','transportation','market_charges','selling_other')),0) AS selling,
        coalesce(sum(amount_inr),0) AS expenses,
        coalesce(sum(amount_inr) FILTER(WHERE paid_on IS NOT NULL),0) AS paid_expenses,
        (SELECT count(*) FROM farm_finance.sales WHERE cycle_id IN (SELECT id FROM scope)) AS sale_count,
        (SELECT coalesce(sum(gross_inr),0) FROM farm_finance.sales WHERE cycle_id IN (SELECT id FROM scope)) AS gross,
        (SELECT coalesce(sum(p.amount_inr),0) {PAYMENTS}
            WHERE p.cycle_id IN (SELECT id FROM scope) AND r.payment_id IS NULL) AS payments
    FROM current_expenses""", key=key).mappings().one()
    costs, revenue, paid = row["expenses"], row["gross"], row["payments"]
    totals = RecordedTotals(
        expense_count=row["expense_count"], sale_count=row["sale_count"],
        cultivation_expenses_inr=costs-row["selling"], selling_expenses_inr=row["selling"],
        recorded_expenses_inr=costs, paid_expenses_inr=row["paid_expenses"], gross_sales_inr=revenue,
        net_sales_inr=revenue-row["selling"], recorded_profit_inr=revenue-costs,
        payments_received_inr=paid, outstanding_inr=revenue-paid, recorded_cash_flow_inr=paid-row["paid_expenses"],
    )
    return totals, row["cycle_count"]


def farm_summary(db, farm):
    owned(db, "farms", farm)
    totals, count = rollup(db, farm, farm=True)
    return FarmFinanceSummary(farm_id=farm, cycle_count=count, totals=totals)


def budget_status(db, cycle, costs):
    found = budget_versions(db, cycle, 1, 0)
    active = found[0] if found else None
    original = sql(db, """SELECT * FROM farm_finance.budget_versions WHERE cycle_id=:cycle AND revision=1""",
                   cycle=cycle).mappings().first()
    allocated = active["allocated_inr"] if active else None
    return BudgetSummary(
        original=public(original) if original else None, current=active, recorded_expenditure_inr=costs,
        remaining_inr=allocated-costs if allocated is not None else None,
        utilization_percent=ratio(costs*100, allocated),
        exceeded=allocated is not None and costs > allocated,
    )


def summary(db, cycle):
    totals,_ = rollup(db, cycle)
    stock = inventory(db, cycle)
    costs = totals.recorded_expenses_inr
    budget = budget_status(db, cycle, costs)
    categories = read_rows(sql(db, """SELECT category,sum(amount_inr) AS recorded_inr,
        coalesce(sum(amount_inr) FILTER(WHERE paid_on IS NOT NULL),0) AS paid_inr
        FROM farm_finance.expense_latest WHERE cycle_id=:cycle AND action<>'reversed' GROUP BY category ORDER BY category""",
        cycle=cycle))
    alerts = []
    if budget.current is None:
        alerts.append("no_budget")
    elif budget.exceeded:
        alerts.append("budget_exceeded")
    elif budget.current.allocated_inr and costs * 100 >= budget.current.allocated_inr * budget.current.alert_percent:
        alerts.append("budget_near")
    if not totals.expense_count:
        alerts.append("no_expenses")
    if totals.outstanding_inr:
        alerts.append("payment_pending")
    unrecovered = max(ZERO, -totals.recorded_profit_inr)
    production_cost = totals.cultivation_expenses_inr
    return CycleFinanceSummary(
        cycle_id=cycle, budget=budget, inventory=stock, totals=totals, category_totals=categories,
        roi_percent=ratio(totals.recorded_profit_inr*100, costs),
        cost_per_saleable_kg_inr=ratio(production_cost, stock.saleable_harvest_kg) if totals.expense_count else None,
        break_even_inr_per_kg=price_to_recover(costs, stock.saleable_harvest_kg+stock.opening_kg-stock.loss_kg) if costs else None,
        unrecovered_cost_inr=unrecovered, break_even_remaining_inr_per_kg=price_to_recover(unrecovered,stock.available_kg) if costs else None,
        alerts=alerts,
    )


def context(db, cycle):
    view = summary(db, cycle)
    active = view.budget.current
    return FinancialContext(
        cycle_id=cycle, budget_inr=active.allocated_inr if active else None,
        recorded_expenses_inr=view.totals.recorded_expenses_inr, remaining_budget_inr=view.budget.remaining_inr,
        recorded_sales_inr=view.totals.gross_sales_inr, available_inventory_kg=view.inventory.available_kg,
        outstanding_inr=view.totals.outstanding_inr, unrecovered_cost_inr=view.unrecovered_cost_inr,
        break_even_remaining_inr_per_kg=view.break_even_remaining_inr_per_kg,
    )
