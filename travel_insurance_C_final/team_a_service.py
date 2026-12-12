"""[A Module] AI risk analysis / insurance recommendation / AI advisor chat — Python service.

Interface contract (see A_B Integration Guide):
    analyze_trip(trip_info) -> dict          # trip risk analysis
    chat(question, trip_info=None) -> str    # AI advisor chat

English UI edition (team review 2026-12-11): rules, reasons, summaries and
advisor scripts are all in English, aligned with the English insurance-type
vocabulary shared with B's catalog (single alignment axis — must match exactly).

Field compatibility: accepts start_date/end_date (UI form) and
departure_date/return_date (React-era contract); transport may be str or list;
activities/transport default to empty. Free-text `description` hints are matched
in both English and Chinese (additive only — never removes checked items).

Output structure:
    {
      "summary": str,            # overall risk report
      "risk_level": str,        # "Attention required" / "Moderate" / "Low"
      "needs": [str],            # deduped insurance-type list (matches B's product type)
      "risks": [{"scene", "risk", "insurance_type", "level", "reason"}]
    }

Insurance type vocabulary (must equal B's product `type` field, word for word):
    Flight Delay Insurance / Flight Cancellation Insurance / Aviation Accident
    Insurance / Baggage Delay Insurance / General Accident Insurance /
    Travel Medical Insurance / Ski Insurance / Water Sports Insurance /
    Outdoor Sports Insurance
"""

# ---------------------------------------------------------------------------
# Normalization helpers
# ---------------------------------------------------------------------------


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value else []
    return list(value)


def _normalize_trip(trip_info):
    """Accept both the UI form fields and the React-era contract field names."""
    trip = dict(trip_info or {})
    return {
        "departure": str(trip.get("departure") or ""),
        "destination": str(trip.get("destination") or ""),
        "start_date": trip.get("start_date") or trip.get("departure_date") or "",
        "end_date": trip.get("end_date") or trip.get("return_date") or "",
        "duration": int(trip.get("duration") or 0),
        "transport": _as_list(trip.get("transport")),
        "activities": _as_list(trip.get("activities")),
        "budget": float(trip.get("budget") or 0),
        "description": str(trip.get("description") or ""),
    }


# Free-text hints, bilingual: matched additively into the checked sets.
_ACTIVITY_HINTS = {
    "Skiing": ["ski", "skiing", "滑雪"],
    "Ice Skating": ["ice skating", "skating", "滑冰"],
    "Snowmobiling": ["snowmobile", "雪地摩托"],
    "Diving": ["diving", "dive", "潜水"],
    "Surfing": ["surfing", "surf", "冲浪"],
    "Swimming": ["swimming", "swim", "游泳"],
    "River Rafting": ["rafting", "漂流"],
    "Mountain Climbing": ["mountain climbing", "climbing mountain", "登山"],
    "Hiking": ["hiking", "hike", "trekking", "徒步"],
    "Rock Climbing": ["rock climbing", "攀岩"],
    "Bungee Jumping": ["bungee", "蹦极"],
    "Cycling": ["cycling", "biking", "骑行"],
    "Camping": ["camping", "露营"],
}
_TRANSPORT_HINTS = {
    "Flight": ["flight", "fly", "flying", "plane", "airplane", "airport", "飞机", "航班"],
    "High-Speed Rail": ["high-speed rail", "high speed rail", "train", "高铁", "火车"],
    "Self-Drive": ["self-drive", "self drive", "road trip", "driving", "自驾"],
    "Car Rental": ["rental car", "rent a car", "car rental", "租车"],
}


def _merge_description_hints(trip):
    """Merge free-text activity/transport keywords into the checked sets (additive only).

    If a traveler writes 'mainly skiing at Yabuli' in the notes but forgets to
    tick Skiing, the risk analysis still catches it.
    """
    text = trip["description"].lower()
    if not text:
        return trip
    for activity, keywords in _ACTIVITY_HINTS.items():
        if any(k in text for k in keywords) and activity not in trip["activities"]:
            trip["activities"].append(activity)
    for mode, keywords in _TRANSPORT_HINTS.items():
        if any(k in text for k in keywords) and mode not in trip["transport"]:
            trip["transport"].append(mode)
    return trip


def _fmt_money(value):
    """50000 -> '50,000'."""
    try:
        return f"{float(value):,.0f}"
    except (TypeError, ValueError):
        return "as per policy terms"


# ---------------------------------------------------------------------------
# Risk rule base (21 rules; mirrors src/engine/riskRules.ts)
# level: "Low" = rare or manageable; "Medium" = common or skill-dependent;
#        "High" = high speed / altitude / underwater / extreme sport
# ---------------------------------------------------------------------------

RISK_RULES = [
    # ---- Transport: Flight ----
    {"scene": "Air travel", "risk": "Flight delay", "insurance_type": "Flight Delay Insurance", "level": "Medium",
     "reason": "Winter storms and summer thunderstorms frequently delay flights; a delay allowance covers the extra meals and hotel nights while you wait",
     "match": lambda t, a: "Flight" in t},
    {"scene": "Air travel", "risk": "Flight cancellation", "insurance_type": "Flight Cancellation Insurance", "level": "Low",
     "reason": "Severe weather or air-traffic control can cancel a flight; rebooking and accommodation losses are compensable",
     "match": lambda t, a: "Flight" in t},
    {"scene": "Air travel", "risk": "Aviation accident", "insurance_type": "Aviation Accident Insurance", "level": "Low",
     "reason": "Extremely rare, but this cover offers a high sum insured for a very small premium — cheap peace of mind",
     "match": lambda t, a: "Flight" in t},
    {"scene": "Air travel", "risk": "Baggage delay / loss", "insurance_type": "Baggage Delay Insurance", "level": "Low",
     "reason": "Baggage misroutes are not rare on connecting itineraries; this covers essentials you buy while waiting",
     "match": lambda t, a: "Flight" in t},
    # ---- Transport: Self-Drive / Car Rental ----
    {"scene": "Self-drive / rental", "risk": "Road accident / unfamiliar roads", "insurance_type": "General Accident Insurance", "level": "Medium",
     "reason": "Unfamiliar roads, local rules and long hours behind the wheel raise accident risk above daily driving — make sure accident cover is adequate",
     "match": lambda t, a: ("Self-Drive" in t or "Car Rental" in t)},
    # ---- Transport: High-Speed Rail (very safe; general cover suffices) ----
    {"scene": "Rail travel", "risk": "Accidents in stations and onboard", "insurance_type": "General Accident Insurance", "level": "Low",
     "reason": "High-speed rail is extremely punctual and safe; general accident cover is sufficient, no dedicated rail product needed",
     "match": lambda t, a: "High-Speed Rail" in t},
    # ---- Base protection: always present ----
    {"scene": "Entire trip", "risk": "Everyday accidents (falls, collisions)", "insurance_type": "General Accident Insurance", "level": "Medium",
     "reason": "You spend the whole trip in unfamiliar surroundings, so everyday accident risk is constant — general accident cover is the foundation",
     "match": lambda t, a: True},
    {"scene": "Entire trip", "risk": "Sudden illness / unexpected medical bills", "insurance_type": "Travel Medical Insurance", "level": "Medium",
     "reason": "Away-from-home medical care is expensive and your usual reimbursement rate may drop — travel medical cover absorbs the surprise",
     "match": lambda t, a: True},
    # ---- Snow activities -> Ski Insurance ----
    {"scene": "Skiing", "risk": "Ski falls / sport injuries", "insurance_type": "Ski Insurance", "level": "High",
     "reason": "Skiing is a high-risk sport normally excluded from general accident cover — you need a product that explicitly covers skiing",
     "match": lambda t, a: "Skiing" in a},
    {"scene": "Ice skating", "risk": "Falls on the ice", "insurance_type": "Ski Insurance", "level": "Medium",
     "reason": "Falls are the most common skating accident and can cause fractures or concussion; ice sports are usually excluded from general cover",
     "match": lambda t, a: "Ice Skating" in a},
    {"scene": "Snowmobiling", "risk": "Snowmobile collision / rollover", "insurance_type": "Ski Insurance", "level": "High",
     "reason": "High speed on unpredictable snow makes collisions and rollovers a real risk, and most general policies list it as excluded",
     "match": lambda t, a: "Snowmobiling" in a},
    # ---- Water activities -> Water Sports Insurance ----
    {"scene": "Diving", "risk": "Diving accidents / decompression sickness", "insurance_type": "Water Sports Insurance", "level": "High",
     "reason": "Diving is an underwater high-risk activity — barotrauma and decompression sickness are serious; confirm the policy explicitly covers diving",
     "match": lambda t, a: "Diving" in a},
    {"scene": "Surfing", "risk": "Surfing injuries / drowning", "insurance_type": "Water Sports Insurance", "level": "Medium",
     "reason": "Surfing demands fitness and skill; waves and reefs both cause injuries, and sea sports are usually excluded from general cover",
     "match": lambda t, a: "Surfing" in a},
    {"scene": "Swimming", "risk": "Drowning / slips at the pool", "insurance_type": "Water Sports Insurance", "level": "Low",
     "reason": "Open-water swimming carries drowning risk and pools are slippery — cheap water sports cover closes the gap",
     "match": lambda t, a: "Swimming" in a},
    {"scene": "River rafting", "risk": "Falls overboard / impact injuries", "insurance_type": "Water Sports Insurance", "level": "Medium",
     "reason": "You will get wet and rocks are hard; confirm the policy lists rafting among covered activities",
     "match": lambda t, a: "River Rafting" in a},
    # ---- Outdoor activities -> Outdoor Sports Insurance ----
    {"scene": "Mountain climbing", "risk": "Falls / hypothermia", "insurance_type": "Outdoor Sports Insurance", "level": "Medium",
     "reason": "Mountain weather changes fast and trails are slippery; choose outdoor cover that includes emergency rescue",
     "match": lambda t, a: "Mountain Climbing" in a},
    {"scene": "Hiking", "risk": "Ankle sprains / getting lost", "insurance_type": "Outdoor Sports Insurance", "level": "Low",
     "reason": "Long hikes invite ankle sprains and mountain rescue is costly — outdoor cover typically includes rescue services",
     "match": lambda t, a: "Hiking" in a},
    {"scene": "Rock climbing", "risk": "Climbing falls", "insurance_type": "Outdoor Sports Insurance", "level": "High",
     "reason": "Climbing is an extreme altitude sport with severe fall consequences, almost never covered by general accident policies",
     "match": lambda t, a: "Rock Climbing" in a},
    {"scene": "Bungee jumping", "risk": "Equipment / altitude risk", "insurance_type": "Outdoor Sports Insurance", "level": "High",
     "reason": "Bungee demands flawless equipment and procedures and is listed as excluded by most general policies — dedicated cover is required",
     "match": lambda t, a: "Bungee Jumping" in a},
    {"scene": "Cycling", "risk": "Falls / traffic collisions", "insurance_type": "Outdoor Sports Insurance", "level": "Low",
     "reason": "Cycling falls and collisions with vehicles are more likely than on foot — worth adding outdoor cover for cycling trips",
     "match": lambda t, a: "Cycling" in a},
    {"scene": "Camping", "risk": "Wilderness exposure / illness", "insurance_type": "Outdoor Sports Insurance", "level": "Low",
     "reason": "Overnights outdoors bring temperature swings and campsite hazards — add outdoor cover that includes camping scenarios",
     "match": lambda t, a: "Camping" in a},
]

ALL_TYPES = [
    "Flight Delay Insurance", "Flight Cancellation Insurance",
    "Aviation Accident Insurance", "Baggage Delay Insurance",
    "General Accident Insurance", "Travel Medical Insurance",
    "Ski Insurance", "Water Sports Insurance", "Outdoor Sports Insurance",
]

ACTIVITY_SPECIALTY = {
    "Skiing": ("Ski Insurance", "high-risk sport"),
    "Ice Skating": ("Ski Insurance", "ice sport"),
    "Snowmobiling": ("Ski Insurance", "high-speed snow sport"),
    "Diving": ("Water Sports Insurance", "underwater high-risk activity"),
    "Surfing": ("Water Sports Insurance", "ocean sport"),
    "Swimming": ("Water Sports Insurance", "water activity"),
    "River Rafting": ("Water Sports Insurance", "whitewater sport"),
    "Mountain Climbing": ("Outdoor Sports Insurance", "mountain sport"),
    "Hiking": ("Outdoor Sports Insurance", "long-duration outdoor activity"),
    "Rock Climbing": ("Outdoor Sports Insurance", "extreme altitude sport"),
    "Bungee Jumping": ("Outdoor Sports Insurance", "extreme altitude sport"),
    "Cycling": ("Outdoor Sports Insurance", "road sport"),
    "Camping": ("Outdoor Sports Insurance", "outdoor overnight activity"),
}


# ---------------------------------------------------------------------------
# Interface 1: trip risk analysis
# ---------------------------------------------------------------------------


def analyze_trip(trip_info):
    """Trip plan -> risk assessment + insurance needs list."""
    trip = _merge_description_hints(_normalize_trip(trip_info))

    risks = [
        {k: rule[k] for k in ("scene", "risk", "insurance_type", "level", "reason")}
        for rule in RISK_RULES
        if rule["match"](trip["transport"], trip["activities"])
    ]
    needs = list(dict.fromkeys(r["insurance_type"] for r in risks))

    return {
        "summary": _build_summary(trip, risks, needs),
        "risk_level": _overall_level(risks),
        "needs": needs,
        "risks": risks,
    }


def _overall_level(risks):
    if any(r["level"] == "High" for r in risks):
        return "Attention required"
    if any(r["level"] == "Medium" for r in risks):
        return "Moderate"
    return "Low"


def _build_summary(trip, risks, needs):
    if not risks:
        return ("No significant risk scenarios detected for this trip. If you'd like a safety net, "
                "keep General Accident Insurance and Travel Medical Insurance as base protection.")

    scenes = []
    for scene in dict.fromkeys(r["scene"] for r in risks):
        items = ", ".join(r["risk"] for r in risks if r["scene"] == scene)
        scenes.append(f"{scene} ({items})")

    route = f"{trip['departure']} to {trip['destination']}"
    if trip["duration"] > 0:
        route += f", {trip['duration']} days"
    summary = (f"{route}: {len(risks)} risk scenarios identified — {'; '.join(scenes)}. "
               f"Recommended coverage: {', '.join(needs)}.")

    high = sum(1 for r in risks if r["level"] == "High")
    if high:
        summary += f" {high} of them are high risk — prioritize sum insured for those."
    if trip["budget"] > 0:
        summary += (f" Your budget is CNY {_fmt_money(trip['budget'])}; "
                    "compare plans on the Portfolio page and adjust tiers freely.")
    return summary


# ---------------------------------------------------------------------------
# Interface 2: AI advisor chat
# ---------------------------------------------------------------------------


def _b_products(insurance_type=None):
    """Best-effort call into B's catalog (team_b_service.get_products).

    Returns [] when B is absent or fails — the advisor degrades gracefully
    and never breaks the chat because of B. insurance_type=None returns
    the full catalog (used for LLM grounding).
    """
    try:
        from importlib import import_module

        module = import_module("team_b_service")
        fn = getattr(module, "get_products", None)
        if not callable(fn):
            return []
        raw = fn(required_types=[insurance_type] if insurance_type else None)
        if isinstance(raw, dict):
            raw = raw.get("products", [])
        return [p for p in raw if isinstance(p, dict)] if raw else []
    except Exception:
        return []


def _product_lines(products):
    lines = []
    for p in products:
        lines.append(
            f"- {p.get('company', 'Insurer')} '{p.get('name', 'Unnamed product')}' "
            f"CNY {_fmt_money(p.get('price', 0))}: medical sum insured CNY "
            f"{_fmt_money(p.get('medical_coverage', 0))}, accidental death/disability CNY "
            f"{_fmt_money(p.get('death_coverage', p.get('accident_coverage', 0)))}"
        )
    return lines


def _find_type_in(text):
    for t in ALL_TYPES:
        if t.lower() in text:
            return t
    lowered = {
        "flight delay": "Flight Delay Insurance",
        "cancellation": "Flight Cancellation Insurance",
        "aviation": "Aviation Accident Insurance",
        "baggage": "Baggage Delay Insurance",
        "general accident": "General Accident Insurance",
        "medical": "Travel Medical Insurance",
        "ski": "Ski Insurance",
        "water": "Water Sports Insurance",
        "outdoor": "Outdoor Sports Insurance",
    }
    for key, t in lowered.items():
        if key in text:
            return t
    return None


def _greet_reply():
    return ("Hello! I'm your Beacon insurance advisor.\n"
            "I can help you with:\n"
            "- Policy wording (e.g. 'If I get hurt skiing, does general accident insurance pay?')\n"
            "- Comparing products across insurers\n"
            "- How claims work\n"
            "Or just tell me your travel plans and I'll figure out what coverage you need.")


def _delay_claim_reply(trip):
    dest = f"your flights to and from {trip['destination']}" if trip and trip.get("destination") else "your flight"
    return ("Flight delay claims are fully automatic — a Beacon signature feature:\n"
            f"1. After purchase, Beacon keeps tracking {dest};\n"
            "2. The moment a delay meets the payout threshold, the claim is filed automatically and you're notified;\n"
            "3. No forms from you — track progress in the Claims Center.\n"
            "Only supplementary documents ever need a human; AI handles the rest.")


def _claims_reply():
    return ("Claims come in two flavours:\n"
            "[Automatic] Flight delay claims need no filing — Beacon detects and files for you.\n"
            "[Assisted] For injuries and medical care, the Claims Center walks you through 5 steps:\n"
            "1. Select the policy;  2. Upload the hospital diagnosis;  3. Upload medical invoices;\n"
            "4. Add medical records (and a traffic-accident report if applicable);  5. Submit.\n"
            "AI checks your documents for completeness, fills the application and tracks progress. "
            "After the trip ends, Beacon also proactively reminds you about benefits you might have missed.")


def _exclusion_reply():
    return ("Common exclusions include: professional competitions, influence of alcohol, pre-existing "
            "conditions, and high-risk activities outside the covered scope (e.g. unlicensed driving, "
            "off-piste runs beyond graded slopes).\n"
            "Every product differs — check the exclusions on each product card.\n"
            "Tell me your planned activities and I'll check whether they're covered.")


def _compare_reply(text):
    insurance_type = _find_type_in(text)
    if not insurance_type:
        return ("Which category would you like to compare? In-catalog types include: Flight Delay, "
                "Aviation Accident, General Accident, Travel Medical, Ski, Water Sports and Outdoor "
                "Sports insurance.\n"
                "For example: 'Which ski insurance is best?'")
    lines = _product_lines(_b_products(insurance_type))
    if not lines:
        return (f"Products under '{insurance_type}' are provided by B's catalog, which isn't connected yet.\n"
                "Try again later, or browse the Portfolio page in the meantime.")
    return (f"Comparing '{insurance_type}' products currently on sale:\n" + "\n".join(lines) + "\n"
            "Rule of thumb: spend on high-risk scenarios first (sum insured matters most there); "
            "base tiers are fine for low-risk ones. Coverage is always as defined in the policy terms.")


def _activity_reply(text):
    activity = next((a for a in ACTIVITY_SPECIALTY if a.lower() in text), None)
    if not activity:
        return ("General accident insurance covers everyday accidents (falls, collisions) but usually "
                "excludes high-risk sports.\n"
                "If your trip involves skiing, diving, mountain climbing and the like, you need the "
                "matching specialty cover.\n"
                "Tell me your specific activity and I'll confirm whether it's covered.")
    insurance_type, nature = ACTIVITY_SPECIALTY[activity]
    lines = _product_lines(_b_products(insurance_type))
    body = (f"'{insurance_type}' products on sale:\n" + "\n".join(lines) + "\n") if lines else \
           f"The matching category is '{insurance_type}' — browse live products on the Portfolio page.\n"
    return (f"General accident insurance normally does not cover {activity}, a {nature} — "
            "you need a product that explicitly lists it.\n"
            + body
            + "Note: licensed venues and non-competitive participation are typical preconditions; "
              "the policy wording always prevails.")


def _recommend_reply(trip):
    if not trip:
        return ("I don't have your trip details yet. Create a trip plan first (origin, destination, "
                "dates, transport and activities),\nand I'll analyze the risks and walk you through "
                "the coverage you need.")
    assessment = analyze_trip(trip)
    detail = "\n".join(
        f"- [{r['level']}] {r['risk']} -> {r['insurance_type']}: {r['reason']}"
        for r in assessment["risks"]
    )
    route = f"{trip.get('departure', '')} to {trip.get('destination', '')} ({trip.get('duration', 0)} days)"
    reply = (f"For your trip ({route}), I recommend {len(assessment['needs'])} coverage categories:\n"
             f"{detail}\n")
    budget = float(trip.get("budget") or 0)
    if budget > 0:
        reply += (f"Within your CNY {_fmt_money(budget)} budget, adjust tiers freely on the Portfolio page — "
                  "secure high-risk items first.")
    else:
        reply += "Compare products from each insurer and adjust tiers freely on the Portfolio page."
    return reply


def _price_reply(trip):
    budget = float((trip or {}).get("budget") or 0)
    base = ("Prices for each category update live on the Portfolio page as you pick products.\n"
            "Rule of thumb: max out cover for high-risk activities (skiing, diving), keep base tiers "
            "for low-risk scenarios — a core portfolio typically lands around CNY 100.")
    if budget > 0:
        return f"Your insurance budget is CNY {_fmt_money(budget)}.\n" + base
    return base


def _effective_reply(trip):
    if trip and trip.get("start_date"):
        return (f"Policies take effect on your departure date ({trip['start_date']}) and run until "
                f"your return date ({trip['end_date']}).\n"
                "Electronic policies appear under My Policies right after purchase.")
    return ("Policies run from your departure date to your return date. "
            "Electronic policies appear under My Policies right after purchase.")


def _medical_reply():
    return ("Sudden illness and accident medical bills during the trip are covered by Travel Medical "
            "Insurance — outpatient and inpatient care away from home included.\n"
            "For sports like skiing or mountain climbing, sports-related injuries need specialty cover; "
            "medical insurance alone doesn't include them.\n"
            "For claims, upload the diagnosis certificate, invoices and medical records — AI checks "
            "completeness for you.")


def _fallback_reply():
    return ("I'm still learning about that one. What I'm best at:\n"
            "- Policy wording ('Will general accident insurance pay for a ski fall?')\n"
            "- Product comparisons ('Which ski insurance is best?')\n"
            "- Claims ('How does a delay claim work?')\n"
            "Try rephrasing, or tell me about your trip.")


# Intent rules, ordered by priority — first hit wins. Order encodes anti-hijack
# logic: delay-claims before generic claims; compare before wording; recommend
# before activity wording.
QA_RULES = [
    (["hi", "hello", "hey", "你好"], None, lambda q, trip: _greet_reply()),
    (["delay", "cancelled", "canceled", "延误", "取消"], ["claim", "payout", "file", "理赔"],
     lambda q, trip: _delay_claim_reply(trip)),
    (["claim", "claims process", "documents", "reimburse", "理赔"], None, lambda q, trip: _claims_reply()),
    (["exclusion", "not covered", "excluded", "免责"], None, lambda q, trip: _exclusion_reply()),
    (["compare", "which is better", "best", "difference", "vs", "对比"], None, lambda q, trip: _compare_reply(q)),
    (["recommend", "need to buy", "what do i need", "should i buy", "what insurance", "推荐"],
     None, lambda q, trip: _recommend_reply(trip)),
    ([a.lower() for a in ACTIVITY_SPECIALTY] + ["general accident", "travel medical"],
     ["cover", "cover me", "pay", "payout", "wording", "terms", "included", "赔", "保障"],
     lambda q, trip: _activity_reply(q)),
    (["how much", "price", "premium", "expensive", "budget", "多少钱"], None, lambda q, trip: _price_reply(trip)),
    (["effective", "when does", "coverage period", "valid", "policy start", "生效"],
     None, lambda q, trip: _effective_reply(trip)),
    (["sick", "ill", "fever", "hospital", "medical", "生病"], None, lambda q, trip: _medical_reply()),
]


def chat(question, trip_info=None):
    """AI advisor chat entry: question + current trip (optional) -> user-facing reply.

    Hybrid architecture (team decision, 2026-12-11):
      1. If a GLM API key is configured (env), ask the LLM with grounded
         context (live product catalog + trip risk assessment) — see
         llm_advisor.py. Handles open-ended questions the rule base can't.
      2. On ANY failure (no key, network, timeout, bad response) fall back
         to the rule-based advisor below — the demo never breaks offline.

    Replies never promise payouts or exaggerate risk; wording conclusions
    always defer to the insurance contract.
    """
    q = (question or "").strip().lower()
    if not q:
        return _fallback_reply()

    trip = _normalize_trip(trip_info) if trip_info else None
    llm = _llm_or_none(question, trip)
    if llm is not None:
        return llm[0]  # plain-string callers keep the old contract
    return _rule_based_chat(q, trip)


def chat_with_history(question, chat_history, trip_info=None):
    """Chat entry with conversation history. Returns (reply, suggested_types).

    suggested_types is a list of catalog insurance-type names the advisor
    recommends in this answer — the UI renders them as quick "add to
    portfolio" buttons. Empty list when the LLM is offline (the rule path
    reports its deterministic suggestions instead).
    """
    q = (question or "").strip().lower()
    if not q:
        return _fallback_reply(), []

    trip = _normalize_trip(trip_info) if trip_info else None
    llm = _llm_or_none(question, trip, chat_history=chat_history)
    if llm is not None:
        reply, suggested = llm
        return reply, suggested
    return _rule_based_chat(q, trip), _rule_suggestions(q, trip)


def _rule_suggestions(q, trip):
    """Deterministic suggestions from the rule path (LLM offline)."""
    if not trip:
        return []
    try:
        return analyze_trip(trip)["needs"]
    except Exception:
        return []


def _llm_or_none(question, trip, chat_history=None):
    """Best-effort LLM call with grounding.

    Returns (reply, suggested_types) on success, None on any failure.
    suggested types are validated against the catalog vocabulary.
    """
    try:
        from llm_advisor import ask_llm, llm_available, parse_suggestions

        if not llm_available():
            return None
        assessment = analyze_trip(trip) if trip else None
        catalog = _b_products(None) or None
        reply = ask_llm(
            question,
            chat_history or [],
            trip=trip,
            assessment=assessment,
            catalog_products=catalog,
        )
        if not reply:
            return None
        valid_types = [p["type"] for p in (catalog or [])]
        clean, suggested = parse_suggestions(reply, valid_types)
        return clean, suggested
    except Exception:
        return None


def _rule_based_chat(q, trip):
    """The deterministic rule-based advisor (the fallback path)."""
    for any_keys, sub_keys, make_reply in QA_RULES:
        if any(k in q for k in any_keys) and (not sub_keys or any(k in q for k in sub_keys)):
            return make_reply(q, trip)
    return _fallback_reply()
