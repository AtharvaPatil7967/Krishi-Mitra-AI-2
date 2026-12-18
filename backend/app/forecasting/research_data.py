"""Read-only archive profiling and as-of features for the private historical study."""
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta

import numpy as np
from sqlalchemy import text

from app.repositories.database import engine

HORIZONS = (1, 3, 7, 14, 28)
FOLDS = tuple((date.fromisoformat(start), date.fromisoformat(stop)) for start, stop in (
    ("2024-01-01","2024-04-01"), ("2024-04-01","2024-07-01"), ("2024-07-01","2024-09-01"),
))
CALIBRATION_START = date(2024, 9, 1)
FINAL_START = date(2024, 11, 1)
FINAL_END = date(2025, 1, 27)
CROPS = {"tomato", "potato", "onion", "cabbage", "brinjal"}
LAGS = (1, 3, 7, 14, 28)
WINDOWS = (7, 14, 28)
PRICE = ["last", *[f"report_lag_{n}" for n in LAGS], *[f"day_lag_{n}" for n in LAGS],
         *[f"{metric}_{n}" for n in WINDOWS for metric in ("mean", "median", "std")],
         "change_1", "change_7", "previous_reporting_gap"]
CALENDAR = ["target_weekday", "target_month", "season_sin", "season_cos"]
PEERS = ["peer_count", "peer_median", "peer_spread", "peer_age_days"]
IDENTITY = ["commodity_id", "market_id", "variety_id", "grade"]

ARCHIVE_QUERY = """
SELECT p.commodity_id,p.market_id,p.variety_id,p.grade,p.original_unit,p.observed_on,p.modal,
       p.revision,c.name AS crop,m.name AS market,m.parent_id AS district,v.name AS variety,
       a.collected_at,s.id AS source_id,s.url,s.license
FROM price_observations p
JOIN commodities c ON c.id=p.commodity_id
JOIN locations m ON m.id=p.market_id
LEFT JOIN varieties v ON v.id=p.variety_id
JOIN acquisitions a ON a.id=p.acquisition_id
JOIN sources s ON s.id=a.source_id
ORDER BY p.observed_on,p.id
"""


@dataclass
class Series:
    key: tuple
    days: list
    values: dict
    metadata: dict


def read_archive():
    with engine().begin() as db:
        db.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"))
        state = dict(db.execute(text("""SELECT count(*) AS count,
            md5(string_agg(record_hash, ',' ORDER BY id)) AS ordered_md5 FROM price_observations""")).mappings().one())
        state["revision"] = db.scalar(text("SELECT version_num FROM alembic_version"))
        state["published"] = db.scalar(text("SELECT count(*) FROM official_mandi.latest_reported"))
        rows = db.execute(text(ARCHIVE_QUERY)).mappings().all()
    if (state["count"], state["ordered_md5"]) != (35479, "6ef06048a74737cec0942db073f1e28f"):
        raise ValueError("Archive differs from the preregistered historical dataset")
    return rows, state


def profile(rows):
    groups = {}
    for row in rows:
        key = tuple(row[name] for name in IDENTITY)
        groups.setdefault(key, []).append(row)
    inventory, eligible = [], []
    for key, batch in groups.items():
        first = batch[0]
        counts = Counter(row["observed_on"] for row in batch)
        days = sorted(counts)
        units = sorted({row["original_unit"] for row in batch})
        sources = sorted({str(row["source_id"]) for row in batch})
        windows = [sum(day < FOLDS[0][0] for day in days),
                   sum(FOLDS[0][0] <= day < CALIBRATION_START for day in days),
                   sum(CALIBRATION_START <= day < FINAL_START for day in days),
                   sum(FINAL_START <= day < FINAL_END for day in days)]
        reasons = []
        if first["crop"] not in CROPS:
            reasons.append("outside five target crops")
        if key[3] != "FAQ" or key[2] is None:
            reasons.append("outside exact FAQ cohort")
        if units != ["INR_PER_QUINTAL"] or len(sources) != 1:
            reasons.append("mixed or unverified price basis")
        duplicates = len(batch)-len(days)
        if duplicates:
            reasons.append("multiple records on exact date")
        if any(actual < minimum for actual, minimum in zip(windows,[60,45,25,25])):
            reasons.append("insufficient observations in one or more frozen partitions")
        record = {
            **dict(zip(IDENTITY,key)), **{name:first[name] for name in ("crop","market","district","variety")},
            "n":len(batch), "distinct_dates":len(days), "duplicate_dates_excess":duplicates,
            "first":str(days[0]), "last":str(days[-1]), "missing_calendar_days":(days[-1]-days[0]).days+1-len(days),
            "max_gap":max(((b-a).days for a,b in zip(days,days[1:])), default=0),
            "windows":windows, "units":units, "sources":sources, "eligible":not reasons, "reasons":reasons,
        }
        inventory.append(record)
        if not reasons:
            eligible.append(Series(key, days, {row["observed_on"]:float(row["modal"]) for row in batch}, record))
    publishers = sorted({(row["url"],row["license"]) for row in rows})
    return {"rows":len(rows),"start":str(rows[0]["observed_on"]),"end":str(rows[-1]["observed_on"]),
            "crops":dict(Counter(row["crop"] for row in rows)), "markets":len({row["market_id"] for row in rows}),
            "varieties":len({row["variety_id"] for row in rows if row["variety_id"]}),
            "grades":dict(Counter(str(row["grade"]) for row in rows)),
            "units":dict(Counter(row["original_unit"] for row in rows)),
            "revisions":dict(Counter(row["revision"] for row in rows)),
            "sources":[dict(url=url,license=license) for url,license in publishers],
            "retrieval_start":str(min(row["collected_at"] for row in rows)),
            "retrieval_end":str(max(row["collected_at"] for row in rows)),
            "series":sorted(inventory,key=lambda row:(row["crop"],row["market"],str(row["variety"]),str(row["grade"])))}, eligible


def observe(series, issue, peers=()):
    """An issue may see its archived same-day closing report under the documented proxy."""
    index = bisect_right(series.days, issue)
    if index < 29 or series.days[index-1] != issue:
        raise ValueError("Need an observed origin and 28 earlier reports")
    history = np.array([series.values[day] for day in series.days[index-29:index]])
    result = {"last":history[-1]}
    for lag in LAGS:
        result[f"report_lag_{lag}"] = history[-1-lag]
        result[f"day_lag_{lag}"] = series.values.get(issue-timedelta(days=lag), np.nan)
    for width in WINDOWS:
        values = history[-width:]
        for name, fn in (("mean",np.mean), ("median",np.median), ("std",np.std)):
            result[f"{name}_{width}"] = fn(values)
    result.update(change_1=history[-1]-history[-2], change_7=history[-1]-history[-8],
                  previous_reporting_gap=(issue-series.days[index-2]).days)
    nearby = []
    for peer in peers:
        # Same-day publication order is unavailable. Require a prior day even for research.
        previous = bisect_left(peer.days, issue)-1
        if previous >= 0:
            day = peer.days[previous]
            if (issue-day).days <= 7:
                nearby.append((peer.values[day],(issue-day).days))
    median = np.median([value for value,_ in nearby]) if nearby else np.nan
    result.update(peer_count=len(nearby), peer_median=median, peer_spread=history[-1]-median,
                  peer_age_days=min((age for _,age in nearby), default=np.nan))
    return result


def make_rows(series):
    evidence, missing = [], []
    for item in series:
        peers = [peer for peer in series if peer.key[1] != item.key[1]
                 and peer.key[0] == item.key[0] and peer.key[2:] == item.key[2:]
                 and peer.metadata["district"] == item.metadata["district"]
                 and peer.metadata["sources"] == item.metadata["sources"]]
        label = " / ".join(item.metadata[name] for name in ("crop","market","variety","grade"))
        for issue in item.days[28:]:
            if issue >= FINAL_END:
                break
            historical = observe(item, issue, peers)
            for horizon in HORIZONS:
                target = issue+timedelta(days=horizon)
                if target >= FINAL_END:
                    continue
                shared = dict(zip(IDENTITY,item.key)) | dict(series=label, origin=issue, target=target,
                                                            horizon=horizon, crop=item.metadata["crop"], market=item.metadata["market"])
                if target not in item.values:
                    if target >= item.days[0] and target <= item.days[-1]:
                        missing.append(shared)
                    continue
                angle = 2*np.pi*target.timetuple().tm_yday/365.25
                annual = target-timedelta(days=365)
                evidence.append(shared | historical | dict(
                    actual=item.values[target], seasonal365=item.values.get(annual,np.nan) if annual<=issue else np.nan,
                    target_weekday=target.weekday(),target_month=target.month,season_sin=np.sin(angle),season_cos=np.cos(angle)))
    return evidence, missing


def partition(rows, start, end):
    return (rows[rows.target < start], rows[(rows.origin >= start) & (rows.target < end)])


def scale_by_series(series, cutoff):
    scales = {}
    for item in series:
        history = [item.values[day] for day in item.days if day < cutoff]
        name = " / ".join(item.metadata[key] for key in ("crop","market","variety","grade"))
        scales[name] = float(np.mean(np.abs(np.diff(history)))) if len(history)>1 else 0
    return scales
