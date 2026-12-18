"""Exact research estimates. Weather values are never substituted for inputs."""
from decimal import Decimal, localcontext

from app.environment.contracts import Balance, ScenarioResult, WaterResult
from app.farm.service import AREA
from app.finance.calculations import ZERO, rounded

THOUSAND=Decimal(1000)


def litres(volume):
    return volume.amount*(THOUSAND if volume.unit=="m3" else 1)


def water_balance(bucket, et_day):
    storage=bucket.initial_water_mm
    overflow=deficit=ZERO
    for day in bucket.daily_credits:
        supply=storage+day.effective_rain_mm+day.net_irrigation_mm
        overflow+=max(ZERO,supply-bucket.capacity_mm)
        remaining=min(supply,bucket.capacity_mm)-et_day
        deficit+=max(ZERO,-remaining)
        storage=max(ZERO,remaining)
    return Balance(final_water_mm=storage,overflow_mm=overflow,supplemental_net_mm=deficit,
                   initial_water_mm=bucket.initial_water_mm)


def estimate(entry, area, budget):
    missing=[]
    raw_et=entry.reference_et_mm_per_day
    if raw_et is None: missing.append("Reference evapotranspiration")
    if entry.coefficient is None: missing.append("Crop coefficient with applicable provenance")
    if area is None: missing.append("Plot area")
    if entry.efficiency_percent is None: missing.append("Irrigation efficiency")
    if entry.available_water is None: missing.append("Available water")
    if entry.costs is None: missing.append("Irrigation cost assumptions")
    if budget is None: missing.append("Available investment budget")
    et_day=raw_et*entry.coefficient if raw_et is not None and entry.coefficient is not None else None
    etc=et_day*entry.days if et_day is not None else None
    net=None
    soil=entry.bucket
    balance=water_balance(soil,et_day) if soil and et_day is not None else None
    if not soil:
        missing.append("Measured initial root-zone water and storage capacity for a soil-water balance")
        if entry.effective_rain_mm is None: missing.append("Effective rainfall for the period")
        if entry.net_irrigation_already_applied is None: missing.append("Net water already applied in the period")
    if area is not None and etc is not None:
        if balance:
            net=balance.supplemental_net_mm*area
        elif entry.effective_rain_mm is not None and entry.net_irrigation_already_applied is not None:
            net=max(ZERO,(etc-entry.effective_rain_mm)*area-litres(entry.net_irrigation_already_applied))
    gross=net*100/entry.efficiency_percent if net is not None and entry.efficiency_percent is not None else None
    available=litres(entry.available_water) if entry.available_water is not None else None
    shortfall=max(ZERO,gross-available) if available is not None and gross is not None else None
    cost=None
    if gross is not None and entry.costs is not None:
        fees=entry.costs
        cost=rounded(gross*fees.per_m3_inr/THOUSAND)+fees.electricity_inr+fees.fuel_inr+fees.labour_inr+fees.other_inr
    budget_gap=max(ZERO,cost-budget) if cost is not None and budget is not None else None
    def status(gap):
        return "insufficient_information" if gap is None else "exceeds" if gap else "fits"
    return ScenarioResult(label=entry.label,assumptions=entry,etc_mm=etc,
        crop_water_l=etc*area if area is not None and etc is not None else None,
        net_required_l=net,gross_required_l=gross,available_l=available,shortfall_l=shortfall,
        estimated_cost_inr=cost,budget_inr=budget,budget_shortfall_inr=budget_gap,
        water_status=status(shortfall),budget_status=status(budget_gap),balance=balance,missing=missing)


def calculate(body, recorded_area=None, recorded_budget=None):
    with localcontext() as context:
        context.prec=45
        area=body.area.amount*AREA[body.area.unit] if body.area else recorded_area
        source="farmer_assumption" if body.area else "recorded_crop_or_plot" if recorded_area is not None else "unavailable"
        budget_mode=getattr(body,"budget_source","manual")
        budget=recorded_budget if budget_mode=="recorded_remaining" else body.budget_inr
        return WaterResult(crop=body.crop,stage=body.stage,area_m2=area,area_source=source,budget_source=budget_mode,
            method=body.method,scenarios=[estimate(entry,area,budget) for entry in body.scenarios],limitations=[
                "Research estimate based on explicit ET₀, crop coefficient, rainfall and efficiency assumptions.",
                "Effective rainfall and net water already applied are distinct inputs. Enter water credited within the scenario period once.",
                "The daily bucket caps storage before crop water use and treats overflow as a combined loss. It omits separate runoff, drainage and capillary rise.",
                "Verify crop stage, soil conditions, water efficiency and local evidence before any field decision.",
                "A budget balance is spending capacity. Verify available cash separately. Planning saves no activity or expense.",
            ])
