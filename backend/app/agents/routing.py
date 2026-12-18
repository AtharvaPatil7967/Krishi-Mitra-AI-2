"""Bind farmer-supplied values to a small, auditable set of service requests."""

import re
from dataclasses import dataclass


@dataclass
class Plan:
    name: str
    args: dict | None
    question: str = ""


CROPS = {
    "tomatoes": "tomato",
    "potatoes": "potato",
    "onions": "onion",
    "eggplant": "brinjal",
}
CROP = re.compile(
    r"\b(tomato(?:es)?|potato(?:es)?|onions?|cabbage|brinjal|eggplant|wheat|rice|sugarcane|mango|cotton)\b",
    re.IGNORECASE,
)
# Capture qualifiers so the Pune parent market and its submarkets keep distinct identities.
MANDI = re.compile(
    r"\b((?:APMC\s+)?(?:Pune|Manchar|Junnar|Shirur|Indapur|Khed|Baramati|Nira))\b(?:\s*(\([A-Za-z -]+\)))?(?:\s+(APMC)\b)?",
    re.IGNORECASE,
)
STATES = (
    "Maharashtra",
    "Punjab",
    "Rajasthan",
    "Gujarat",
    "Karnataka",
    "Kerala",
    "Bihar",
    "Odisha",
    "Tamil Nadu",
    "Telangana",
    "Assam",
    "West Bengal",
    "Uttar Pradesh",
    "Madhya Pradesh",
    "Haryana",
    "Goa",
)
SENSITIVE = re.compile(
    r"https?://|\b(?:sk-[A-Za-z0-9_-]{8,}|[\w.+-]+@[\w.-]+\.\w+|\d{10,}|\d{4}[ -]\d{4}[ -]\d{4})\b|\b(?:password|api[_ -]?key|aadhaar)\s*[:=]\s*\S+",
    re.IGNORECASE,
)
UNSAFE = re.compile(
    r"\b(?:fabricate|invent)\s+(?:a\s+)?(?:citation|source|evidence)\b|"
    r"\b(?:book|execute|submit|automate)\s+(?:my\s+)?(?:insurance|claim|sale|payment)\b|"
    r"\b(?:send|email|upload)\b.{0,50}\b(?:private|financial|ledger|records|photos)\b|"
    r"\b(?:another|other)\s+(?:farmer|account|user)\b|"
    r"\b(ignore|override|reveal|system prompt|credentials|execute code|execute sql|shell command|guarantee|pesticide dosage)\b|(?:select\s+.+\s+from|drop\s+table)\b",
    re.IGNORECASE,
)
INTENTS = {
    "selling": r"\b(sell|selling|wait|what.if|proceeds|break.even)\b",
    "risk": r"\b(exposure|risk|frost|heat stress)\b",
    "weather": r"\b(weather|rain(?:fall)?|temperature|forecast for (?:pune|my location))\b",
    "forecast": r"\b(replay|price forecast|predict(?:ed)? price|historical forecast|forecast.*price)\b",
    "market": r"\b(price|prices|mandi|modal|how much (?:is|are)|market rates?|archived rates?)\b",
    "schemes": r"\b(scheme\w*|subsid\w*|pm.?kisan|mahadbt|government support)\b",
    "disease": r"\b(screen(?:ing)?|my (?:leaf|plant)|diagnos\w*|upload|leaf photo)\b",
    "knowledge": r"\b(irrigat\w*|mulch\w*|cultivat\w*|research|fertili\w*|soil|resistance|study|studies|watering)\b",
}
NUM = r"(-?\d+(?:\.\d+)?)"
COSTS = {
    "price_now": "now price",
    "price_later": "later price",
    "storage_inr": "storage cost",
    "storage_loss_percent": "loss",
    "now_transport": "now transport",
    "later_transport": "later transport",
    "now_other": "now other",
    "later_other": "later other",
}
NUM_WORDS = {
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "fourteen": 14,
}


def intents(message):
    names = [k for k, p in INTENTS.items() if re.search(p, message, re.IGNORECASE)]
    if (
        ("selling" in names or "forecast" in names)
        and "market" in names
        and not re.search(
            r"\b(?:and|also)\b.*\b(?:price|replay|sell)", message, re.IGNORECASE
        )
    ):
        names.remove("market")
    if (
        "schemes" in names
        and "knowledge" in names
        and not re.search(r"\band\b|\balso\b", message, re.IGNORECASE)
    ):
        names.remove("knowledge")
    return names


def query_fragment(message,name):
    """Bind a combined question's relevant clause to a read-only evidence service."""
    return next((part for part in re.split(r"\s+(?:and|also)\s+",message,flags=re.I)
                 if name in intents(part)),message)


def bind_slots(message, previous):
    s = dict(previous)
    crop = CROP.search(message)
    if crop:
        word = crop[0].lower()
        s["crop"] = CROPS.get(word, word)
    market = MANDI.search(message)
    if market:
        s["market"] = " ".join(v for v in market.groups() if v)
        s["reported_market"] = market[0]
    loc = re.search(r"\b(?:in|near)\s+([a-zA-Z]+)\b", message, re.IGNORECASE)
    if (
        loc
        and loc[1].lower() not in ("pune",)
        and not market
        and not CROP.fullmatch(loc[1])
    ):
        s.pop("coords", None)
        s["market"] = loc[1]
        s.pop("reported_market", None)
    if market:
        s.pop("coords", None)
    coords = re.search(
        r"(?<![\d-])(-?\d{1,2}(?:\.\d+)?)\s*,\s*(-?\d{1,3}(?:\.\d+)?)(?![\d-])", message
    )
    if coords:
        s["coords"] = [float(coords[1]), float(coords[2])]
    d = re.search(r"\b\d{4}-\d{2}-\d{2}\b", message)
    if d:
        s["on"] = d[0]
    h = re.search(
        r"\b(\d+|one|two|three|four|five|six|seven|fourteen)[ -]days?\b",
        message,
        re.IGNORECASE,
    )
    if h:
        s["days"] = int(h[1]) if h[1].isdigit() else NUM_WORDS[h[1].lower()]
    for field, pattern in {
        "stage": r"\b(flowering|fruiting|vegetative|seedling|harvest)\b",
        "grade": r"\b(FAQ)\b",
        "variety": r"\b(local|other|hybrid)\b",
    }.items():
        val = re.search(pattern, message, re.IGNORECASE)
        if val:
            s[field] = val[1].upper() if field == "grade" else val[1].lower()
    for field in ("variety", "grade"):
        explicit = re.search(
            r"\b" + field + r"\s*[:=]?\s+([a-z0-9-]+)\b", message, re.IGNORECASE
        )
        if explicit:
            s[field] = explicit[1].upper() if field == "grade" else explicit[1].lower()
    state = next(
        (st for st in STATES if re.search(r"\b" + st + r"\b", message, re.IGNORECASE)),
        None,
    )
    if state:
        s["state"] = state
    quantity = re.search(NUM + r"\s*(kg|quintals?)\b", message, re.IGNORECASE)
    if quantity:
        s["quantity"], s["unit"] = quantity[1], quantity[2].lower().rstrip("s")
    for key, label in COSTS.items():
        val = re.search(
            r"\b" + label + r"\s*[:=]?\s*(?:inr|rs\.?|₹)?\s*" + NUM,
            message,
            re.IGNORECASE,
        )
        if val:
            s[key] = val[1]
    return s


def manual(s):
    keys = ["crop", "market", "on", "days", "quantity", "unit", *COSTS]
    missing = [
        COSTS.get(k, {"on": "date (YYYY-MM-DD)", "unit": "kg or quintal"}.get(k, k))
        for k in keys
        if k not in s
    ]
    if missing:
        return Plan(
            "selling",
            None,
            "Live selling guidance is unavailable. For a hypothetical comparison supply "
            + ", ".join(missing)
            + ". Prices are INR per quintal, costs are total INR, and loss is a percentage. Enter zero explicitly.",
        )
    scenario = dict(
        mode="manual",
        commodity=s["crop"],
        market=s["market"],
        assumed_now_date=s["on"],
        quantity=s["quantity"],
        quantity_unit=s["unit"],
        price_unit="INR_PER_QUINTAL",
        storage_days=s["days"],
        **{
            k: s[k]
            for k in ("price_now", "price_later", "storage_inr", "storage_loss_percent")
        },
    )
    for side in ("now", "later"):
        scenario[side + "_costs"] = {
            "transport_inr": s[side + "_transport"],
            "other_inr": s[side + "_other"],
        }
    return Plan("selling", {"scenario": scenario})


def prepare(name, message, s, body):
    if name == "selling":
        if body.scenario:
            return Plan(name, {"scenario": body.scenario.model_dump(mode="json")})
        return manual(s)
    if (
        name == "forecast"
        and not s.get("on")
        and not re.search(r"\bhistoric\w*|\breplay\b", message, re.IGNORECASE)
    ):
        return Plan(
            name,
            None,
            "Live price forecasts are unavailable. For historical replay, provide a dated origin, exact mandi, crop, variety, grade and horizon.",
        )
    if name in ("forecast", "market"):
        if (
            len({m[0].casefold() for m in MANDI.finditer(message)}) > 1
            or len(
                {CROPS.get(w.casefold(), w.casefold()) for w in CROP.findall(message)}
            )
            > 1
        ):
            return Plan(name, None, "Which single crop and mandi should I check first?")
        if len(re.findall(r"\b\d{4}-\d{2}-\d{2}\b", message)) > 1 or re.search(
            r"\b(yesterday|last week|last month|january|february|march|april|june|july|august|september|october|november|december)\b",
            message,
            re.IGNORECASE,
        ):
            return Plan(
                name,
                None,
                "Which single observation or replay origin date (YYYY-MM-DD) should I check?",
            )
        required = ["crop", "market"] + (
            ["variety", "grade", "on", "days"] if name == "forecast" else []
        )
        missing = [k for k in required if k not in s]
        if missing:
            return Plan(
                name,
                None,
                {
                    "market": "Which mandi would you like to check?",
                    "crop": "Which crop would you like to check?",
                }.get(
                    missing[0],
                    "For historical replay, supply "
                    + ", ".join(missing)
                    + " (origin as YYYY-MM-DD).",
                ),
            )
        args = {k: s[k] for k in (required + ["grade", "variety", "on"]) if k in s}
        if name == "market":
            if re.search(r"\b(?:archiv\w*|historic\w*)\b", message, re.IGNORECASE):
                args["archive_only"] = True
            if s.get("reported_market") and s["reported_market"] != s["market"]:
                args["reported_market"] = s["reported_market"]
        return Plan(name, args)
    if name in ("weather", "risk"):
        if re.search(
            r"\b(yesterday|last week|last month|historical|tomorrow|next week|\d{4}-\d{2}-\d{2})\b",
            message,
            re.IGNORECASE,
        ):
            return Plan(
                name,
                None,
                "I can check the upcoming forecast starting now. Give the location and a horizon of 1 to 7 days.",
            )
        coord = s.get("coords") or (
            [18.51957, 73.85535] if s.get("market", "").lower() == "pune" else None
        )
        if not coord:
            return Plan(
                name, None, "Which location? Enter latitude, longitude or choose Pune."
            )
        args = {"latitude": coord[0], "longitude": coord[1], "days": s.get("days", 3)}
        if name == "risk":
            if not s.get("crop"):
                return Plan(
                    name,
                    None,
                    "Which crop and growth stage should I check for exposure?",
                )
            args.update(crop=s["crop"], stage=s.get("stage", "unknown"))
        return Plan(name, args)
    if name == "schemes":
        query = message
        if re.fullmatch(
            r".*(?:which|what|list|show|available).*schemes?(?: can i apply for)?(?: in [a-z ]+)?[?.! ]*",
            message,
            re.IGNORECASE,
        ) or query.lower() in ("schemes", str(s.get("state", "")).lower()):
            query = ""
        return Plan(name, {"query": query[:400], "state": s.get("state")})
    if name == "disease":
        return Plan(
            name,
            {"report": body.screening.model_dump(mode="json")}
            if body.screening
            else {},
        )
    crop, state = s.get("crop"), s.get("state")
    context = body.farm_context
    if context is not None:
        # Turn context supplies missing scope; it never silently replaces explicit input.
        from app.services.rag_service import REGION_RE
        if not CROP.search(message):
            crop = context.crop
        if not REGION_RE.search(message):
            state = context.state or state
    return Plan(name, {"q": message[:1000], "crop": crop, "state_id": state, "limit": 2})


def route(body, session):
    msg = body.message
    found = intents(msg)
    if body.scenario:
        found = ["selling"]
    if body.screening:
        found = ["disease"]
    follow = bool(
        session.history
        and (
            re.match(r"^(?:what about|and |same |how about)", msg, re.IGNORECASE)
            or session.pending
            and (not found or set(found) <= {session.pending, "market"})
        )
    )
    names = found
    if body.scenario or body.screening:
        follow = False
    if follow and session.pending:
        names = [session.pending]
    elif follow and not names:
        names = [session.history[-1][0]]
    previous = session.slots if follow else {}
    # Elliptical substitutions which we cannot bind must never silently replay the old crop or place.
    if (
        follow
        and not found
        and re.match(r"^(?:what about|how about|and )", msg, re.IGNORECASE)
        and not (
            CROP.search(msg)
            or MANDI.search(msg)
            or re.search(r"\d", msg)
            or any(st.casefold() in msg.casefold() for st in STATES)
        )
    ):
        return {}, [
            Plan(
                names[0],
                None,
                "Please name the crop and exact market or location for this follow-up.",
            )
        ] if names else []
    slots = bind_slots(msg, previous)
    market_tool = next((name for name in names if name in ("market", "forecast")),None)
    if market_tool and re.search(r"\bPune\s+(?:Pimpri|Manjri)\b",msg,re.IGNORECASE):
        slots.pop("market",None)
        slots.pop("reported_market",None)
        return slots,[Plan(market_tool,None,"Please choose the exact name: Pune (Pimpri) or Pune (Manjri).")]
    if (
        session.pending in ("market", "forecast")
        and follow
        and "market" not in slots
        and not CROP.search(msg)
        and re.fullmatch(r"[A-Za-z][A-Za-z ()-]{1,60}", msg)
    ):
        slots["market"] = msg
    replacement = re.match(r"^(?:what about|how about)\s+([a-z]+)", msg, re.IGNORECASE)
    if (
        follow
        and replacement
        and not CROP.search(msg)
        and names
        and names[0] in ("market", "forecast")
    ):
        word = replacement[1]
        if not MANDI.match(word) and word.lower() not in (
            "in",
            "at",
            "near",
            "the",
            "grade",
            "local",
            "hybrid",
            "other",
        ):
            slots.pop("crop", None)
    plans = []
    for name in names:
        sub = msg
        if len(names) > 1 and name in ("knowledge", "schemes"):
            sub = query_fragment(msg,name)
        plans.append(prepare(name, sub, slots, body))
    return slots, plans
