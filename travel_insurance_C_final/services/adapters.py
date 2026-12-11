"""A/B 接口适配层：C 只调用这里，不依赖队友模块内部写法。"""

from datetime import datetime
from importlib import import_module
from uuid import uuid4

from services.demo_data import DEMO_PRODUCTS


def _load(name):
    # 队友模块尚未放入项目时，返回 None，继续使用本地演示数据。
    try:
        return import_module(name)
    except ModuleNotFoundError as exc:
        if exc.name == name:
            return None
        raise


def integration_status():
    # 只显示可用接口；模块依赖缺失时不让侧边栏中断。
    try:
        a, b = _load("team_a_service"), _load("team_b_service")
    except Exception:
        a, b = None, None
    return {
        "A 风险规划": bool(a and callable(getattr(a, "analyze_trip", None))),
        "A 聊天顾问": bool(a and callable(getattr(a, "chat", None))),
        "B 产品数据": bool(b and callable(getattr(b, "get_products", None))),
        "B 订单接口": bool(b and callable(getattr(b, "create_order", None))),
    }


def _as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def normalize_analysis(data):
    # 统一 A 的返回字段，供 C 页面稳定展示。
    data = dict(data or {})
    risks = _as_list(data.get("risks") or data.get("risk_scenarios"))
    needs = _as_list(data.get("needs") or data.get("insurance_types"))
    if not needs:
        needs = [r.get("insurance_type") for r in risks if isinstance(r, dict)]
    return {
        **data,
        "summary": data.get("summary", "Risk analysis generated."),
        "risk_level": data.get("risk_level", "To assess"),
        "risks": [r for r in risks if isinstance(r, dict)],
        "needs": list(dict.fromkeys(str(x) for x in needs if x)),
    }


def normalize_product(raw):
    # 将 B 的产品字段转换成 C 统一使用的字段。
    raw = dict(raw or {})
    return {
        **raw,
        "id": str(raw.get("id") or raw.get("product_id") or raw.get("product_code") or "UNKNOWN"),
        "company": str(raw.get("company") or raw.get("insurer") or "Insurer"),
        "name": str(raw.get("name") or raw.get("product_name") or "Unnamed product"),
        "type": str(raw.get("type") or raw.get("insurance_type") or "Other"),
        "price": float(raw.get("price", raw.get("premium", 0)) or 0),
        "medical_coverage": raw.get("medical_coverage", raw.get("medical_amount", 0)) or 0,
        "death_coverage": raw.get("death_coverage", raw.get("accidental_death_coverage", 0)) or 0,
        "deductible": raw.get("deductible", "As per policy terms"),
        "coverage": _as_list(raw.get("coverage") or raw.get("coverage_scope")),
        "exclusions": _as_list(raw.get("exclusions") or raw.get("exclusion")),
        "claim_conditions": _as_list(raw.get("claim_conditions") or raw.get("claim_requirements")),
        "effective_time": raw.get("effective_time", "As stated on the policy"),
        "scenarios": _as_list(raw.get("scenarios") or raw.get("applicable_scenarios")),
        "coverage_options": _as_list(raw.get("coverage_options")),
    }


def demo_analyze_trip(trip):
    # Fallback rules when A is not connected; not real risk prediction.
    transport = "、".join(trip.get("transport", []))
    activities = trip.get("activities", [])
    risks = []

    if "Flight" in transport:
        risks.extend([
            {"scene": "Outbound and return", "risk": "Flight delay or cancellation",
             "insurance_type": "Flight Delay Insurance", "level": "Medium",
             "reason": "Round-trip flights involved — check the contractual liability and proof requirements for delays and cancellations."},
            {"scene": "In flight", "risk": "Aviation accident",
             "insurance_type": "Aviation Accident Insurance", "level": "Low",
             "reason": "Consider aviation accident cover and applicable transport definitions based on your risk preference."},
        ])

    activity_map = {
        "Skiing": ("Ski Insurance", "Ski falls and sport injuries"),
        "Ice Skating": ("Ski Insurance", "Ice and snow sport injuries"),
        "Diving": ("Water Sports Insurance", "Water sports injuries"),
        "Surfing": ("Water Sports Insurance", "Water sports injuries"),
        "Mountain Climbing": ("Outdoor Sports Insurance", "Mountain and outdoor accidents"),
        "Hiking": ("Outdoor Sports Insurance", "Accidents while hiking"),
        "Rock Climbing": ("Outdoor Sports Insurance", "Climbing accidents"),
        "Cycling": ("Outdoor Sports Insurance", "Accidents while cycling"),
    }
    for activity in activities:
        for keyword, (insurance, risk_name) in activity_map.items():
            if keyword in activity:
                risks.append({
                    "scene": activity, "risk": risk_name, "insurance_type": insurance,
                    "level": "Attention required",
                    "reason": "Specialty activities may be limited by general policy liability or exclusions; verify covered activities and venues.",
                })
                break

    risks.extend([
        {"scene": "During the trip", "risk": "General accidents",
         "insurance_type": "General Accident Insurance", "level": "Medium",
         "reason": "Watch for accidental death, disability and medical liability during the trip."},
        {"scene": "Entire trip", "risk": "Sudden illness and medical expenses",
         "insurance_type": "Travel Medical Insurance", "level": "Medium",
         "reason": "Watch for medical sums insured, deductibles, hospital scope and emergency rescue liability."},
    ])
    needs = list(dict.fromkeys(r["insurance_type"] for r in risks))
    return normalize_analysis({
        "summary": f"Based on the transport and activities of your {trip.get('departure')} to {trip.get('destination')} trip, {len(risks)} risk scenarios were generated.",
        "risk_level": "Attention required" if any(r["level"] == "Attention required" for r in risks) else "Moderate",
        "risks": risks,
        "needs": needs,
    })


def analyze_trip(trip):
    # 优先调用 A；未接入时切换到本地演示逻辑。
    module = _load("team_a_service")
    fn = getattr(module, "analyze_trip", None) if module else None
    return normalize_analysis(fn(trip)) if callable(fn) else demo_analyze_trip(trip)


def ask_agent(question, trip=None):
    # A 的聊天接口负责自然语言咨询与条款解释。
    module = _load("team_a_service")
    fn = getattr(module, "chat", None) if module else None
    if callable(fn):
        return str(fn(question, trip_info=trip))
    q = question.lower()
    if any(x in q for x in ["ski", "skating", "dive", "sport", "滑雪"]):
        return ("General accident insurance may not cover specialty sports. Check the covered activity "
                "types, venues, skill levels and exclusions in the product wording.")
    if any(x in q for x in ["delay", "cancel", "flight", "延误"]):
        return ("Focus on the delay-duration threshold, covered causes, flight proof requirements, "
                "effective time and claim deadlines in the policy.")
    if any(x in q for x in ["claim", "documents", "invoice", "理赔"]):
        return ("Required documents vary by incident type. Prepare the incident statement, diagnosis, "
                "medical records, invoices or flight certificates; the insurer's requirements prevail.")
    return ("Tell me about your travel activities, transport mode, or the coverage you're curious about. "
            "I'll help you sort out what's covered and what's excluded.")


def get_products(required_types=None):
    # B 已接入时读取真实产品；否则使用虚构演示产品。
    module = _load("team_b_service")
    fn = getattr(module, "get_products", None) if module else None
    if callable(fn):
        raw = fn(required_types=required_types)
        if isinstance(raw, dict):
            raw = raw.get("products", [])
        return [normalize_product(x) for x in _as_list(raw) if isinstance(x, dict)]

    products = [normalize_product(x) for x in DEMO_PRODUCTS]
    if required_types:
        matched = [p for p in products if p["type"] in set(required_types)]
        return matched or products
    return products


def create_order(products, trip):
    # B 负责真实订单；当前没有 B 时只生成本地模拟订单。
    module = _load("team_b_service")
    fn = getattr(module, "create_order", None) if module else None
    if callable(fn):
        order = fn(selected_products=products, trip_info=trip)
        if isinstance(order, dict) and isinstance(order.get("order"), dict):
            order = order["order"]
        if not isinstance(order, dict):
            raise ValueError("B 的 create_order 必须返回字典。")
    else:
        now = datetime.now()
        order = {
            "order_id": f"DEMO-{now:%Y%m%d}-{uuid4().hex[:6].upper()}",
            "policy_id": f"POL-DEMO-{uuid4().hex[:8].upper()}",
            "status": "模拟生成，未真实投保",
        }

    return {
        **order,
        "order_id": order.get("order_id", f"DEMO-ORD-{uuid4().hex[:8].upper()}"),
        "policy_id": order.get("policy_id", f"DEMO-POL-{uuid4().hex[:8].upper()}"),
        "status": order.get("status", "订单状态待同步"),
        "products": order.get("products") or products,
        "total_price": order.get("total_price", sum(float(p.get("price", 0)) for p in products)),
        "start_date": order.get("start_date", trip.get("start_date", "")),
        "end_date": order.get("end_date", trip.get("end_date", "")),
        "created_at": order.get("created_at", datetime.now().strftime("%Y-%m-%d %H:%M")),
    }
