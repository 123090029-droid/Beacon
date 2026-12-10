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
        "summary": data.get("summary", "已生成旅行风险分析。"),
        "risk_level": data.get("risk_level", "待评估"),
        "risks": [r for r in risks if isinstance(r, dict)],
        "needs": list(dict.fromkeys(str(x) for x in needs if x)),
    }


def normalize_product(raw):
    # 将 B 的产品字段转换成 C 统一使用的字段。
    raw = dict(raw or {})
    return {
        **raw,
        "id": str(raw.get("id") or raw.get("product_id") or raw.get("product_code") or "UNKNOWN"),
        "company": str(raw.get("company") or raw.get("insurer") or "保险公司"),
        "name": str(raw.get("name") or raw.get("product_name") or "未命名产品"),
        "type": str(raw.get("type") or raw.get("insurance_type") or "其他"),
        "price": float(raw.get("price", raw.get("premium", 0)) or 0),
        "medical_coverage": raw.get("medical_coverage", raw.get("medical_amount", 0)) or 0,
        "death_coverage": raw.get("death_coverage", raw.get("accidental_death_coverage", 0)) or 0,
        "deductible": raw.get("deductible", "以条款为准"),
        "coverage": _as_list(raw.get("coverage") or raw.get("coverage_scope")),
        "exclusions": _as_list(raw.get("exclusions") or raw.get("exclusion")),
        "claim_conditions": _as_list(raw.get("claim_conditions") or raw.get("claim_requirements")),
        "effective_time": raw.get("effective_time", "以正式保单约定为准"),
        "scenarios": _as_list(raw.get("scenarios") or raw.get("applicable_scenarios")),
        "coverage_options": _as_list(raw.get("coverage_options")),
    }


def demo_analyze_trip(trip):
    # A 未接入时，用规则生成演示风险；不代表真实风险预测。
    transport = "、".join(trip.get("transport", []))
    activities = trip.get("activities", [])
    risks = []

    if "飞机" in transport:
        risks.extend([
            {"scene": "出发及返程", "risk": "航班延误或取消",
             "insurance_type": "航班延误险", "level": "中",
             "reason": "行程包含往返航班，可关注延误、取消的合同责任及证明要求。"},
            {"scene": "飞行途中", "risk": "航空意外",
             "insurance_type": "航空意外险", "level": "低",
             "reason": "可按个人风险偏好了解航空意外保障及适用交通工具。"},
        ])

    activity_map = {
        "滑雪": ("滑雪专项险", "滑雪摔伤及运动意外"),
        "滑冰": ("滑雪专项险", "冰雪运动意外"),
        "潜水": ("综合意外险", "水上运动意外"),
        "冲浪": ("综合意外险", "水上运动意外"),
        "登山": ("综合意外险", "登山及户外意外"),
        "徒步": ("综合意外险", "徒步过程中的意外"),
        "攀岩": ("综合意外险", "攀岩活动意外"),
        "骑行": ("综合意外险", "骑行过程中的意外"),
    }
    for activity in activities:
        for keyword, (insurance, risk_name) in activity_map.items():
            if keyword in activity:
                risks.append({
                    "scene": activity, "risk": risk_name, "insurance_type": insurance,
                    "level": "需重点关注",
                    "reason": "专项活动可能受到普通保险责任或免责条款限制，应核对承保活动和场地。",
                })
                break

    risks.extend([
        {"scene": "目的地旅行期间", "risk": "一般意外事故",
         "insurance_type": "综合意外险", "level": "中",
         "reason": "可关注旅行期间意外身故、伤残及意外医疗责任。"},
        {"scene": "整个旅行期间", "risk": "突发疾病及医疗支出",
         "insurance_type": "旅行医疗险", "level": "中",
         "reason": "可关注医疗保额、免赔额、医院范围及紧急救援责任。"},
    ])
    needs = list(dict.fromkeys(r["insurance_type"] for r in risks))
    return normalize_analysis({
        "summary": f"根据 {trip.get('departure')} 至 {trip.get('destination')} 的出行方式和活动，生成了 {len(risks)} 项演示风险提示。",
        "risk_level": "需重点关注" if any(r["level"] == "需重点关注" for r in risks) else "中等",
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
    if any(x in q for x in ["滑雪", "滑冰", "潜水", "运动"]):
        return "普通意外险不一定承保专项运动。请核对产品条款中的活动类型、场地、运动等级及免责责任。"
    if any(x in q for x in ["延误", "取消", "航班"]):
        return "请重点核对延误时长要求、责任原因、航班证明、保障生效时间及申请期限。"
    if any(x in q for x in ["理赔", "材料", "发票"]):
        return "不同事故所需材料不同。可先准备事故经过、诊断证明、病历、费用凭证或航班证明，最终以保险公司要求为准。"
    return "你可以告诉我旅行活动、交通方式或想了解的保险责任。我会帮助你梳理应关注的保障范围和免责条款。"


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
