"""[A 模块] AI 风险识别 / 保险推荐 / AI 聊天顾问 —— Python 接口版。

按《A_B接口对接指南》约定提供两个函数，文件放在 app.py 同级目录即可：
    analyze_trip(trip_info) -> dict          # 旅行风险分析
    chat(question, trip_info=None) -> str     # AI 顾问聊天

与仓库 React+TS 版（src/engine/）同源的 20 条风险规则 + 顾问话术库，
针对 C 的 Streamlit 表单做了三处适配：
    1. 新增"露营 → 户外运动险"规则（C 的活动选项里有露营，TS 契约暂无）；
    2. trip_info.description（自然语言补充）中的活动/交通关键词会合并进匹配
       ——只增不减：用户漏勾"滑雪"但描述里写了，AI 仍能识别；
    3. risk_level 使用 C 的 UI 词汇（需重点关注 / 中等 / 较低）。

字段兼容：同时接受 start_date/end_date（C 表单）与 departure_date/return_date
（TS 契约）；transport 兼容字符串或列表；activities/transport 缺失按空处理。

输出结构（C 的 adapters.normalize_analysis 会做兜底，本模块已按约定给全）：
    {
      "summary": str,            # 总体风险报告
      "risk_level": str,         # 需重点关注 / 中等 / 较低
      "needs": [str],            # 去重后的保险类型清单（与 B 产品 type 对齐 ★）
      "risks": [{"scene", "risk", "insurance_type", "level", "reason"}]
    }

保险类型词汇（与 B 产品库 type 必须完全一致）：
    航班延误险 / 航班取消险 / 航空意外险 / 行李延误险 / 综合意外险 /
    旅行医疗险 / 滑雪专项险 / 水上运动险 / 户外运动险
"""

# ---------------------------------------------------------------------------
# 工具：旅行计划归一化
# ---------------------------------------------------------------------------


def _as_list(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value else []
    return list(value)


def _normalize_trip(trip_info):
    """兼容 C 表单与 TS 契约两种字段名，输出内部统一结构。"""
    trip = dict(trip_info or {})
    transport = _as_list(trip.get("transport"))
    activities = _as_list(trip.get("activities"))
    budget = float(trip.get("budget") or 0)
    duration = trip.get("duration") or 0
    return {
        "departure": str(trip.get("departure") or ""),
        "destination": str(trip.get("destination") or ""),
        "start_date": trip.get("start_date") or trip.get("departure_date") or "",
        "end_date": trip.get("end_date") or trip.get("return_date") or "",
        "duration": int(duration or 0),
        "transport": transport,
        "activities": activities,
        "budget": budget,
        "description": str(trip.get("description") or ""),
    }


def _merge_description_hints(trip):
    """把自然语言补充中的活动/交通关键词合并进匹配集合（只增不减）。

    这是"自然语言交互"能力的基础：用户在补充描述里写"主要去亚布力滑雪"，
    即使忘了勾选滑雪活动，风险识别也不会漏。
    """
    text = trip["description"].lower()
    if not text:
        return trip
    activity_hints = [
        "滑雪", "滑冰", "雪地摩托", "潜水", "冲浪", "游泳", "漂流",
        "登山", "徒步", "攀岩", "蹦极", "骑行", "露营",
    ]
    transport_hints = {
        "飞机": ["飞机", "航班", "坐飞机", "乘飞机"],
        "高铁": ["高铁", "火车", "动车"],
        "自驾": ["自驾"],
        "租车": ["租车"],
    }
    for hint in activity_hints:
        if hint in text and hint not in trip["activities"]:
            trip["activities"].append(hint)
    for mode, keywords in transport_hints.items():
        if any(k in text for k in keywords) and mode not in trip["transport"]:
            trip["transport"].append(mode)
    return trip


def _fmt_money(value):
    """50000 → '5万'，15000 → '1.5万'，15 → '15'。"""
    try:
        n = float(value)
    except (TypeError, ValueError):
        return "以条款为准"
    if n >= 10000:
        return f"{n / 10000:g}万"
    return f"{n:g}"


# ---------------------------------------------------------------------------
# 风险规则库（20 条 + 露营，与 src/engine/riskRules.ts 同源）
# 风险等级：低=概率低或后果可控；中=较常见或需技巧体能；高=高速/高空/水下/极限
# ---------------------------------------------------------------------------

RISK_RULES = [
    # ---- 交通：飞机 ----
    {"scene": "航空出行", "risk": "航班延误", "insurance_type": "航班延误险", "level": "中",
     "reason": "冬季冰雪、雷雨等天气容易造成航班延误，延误后的额外食宿费用可以用延误险覆盖",
     "match": lambda t, a: "飞机" in t},
    {"scene": "航空出行", "risk": "航班取消", "insurance_type": "航班取消险", "level": "低",
     "reason": "极端天气或航空管制可能导致航班取消，临时改签和住宿损失可用取消险补偿",
     "match": lambda t, a: "飞机" in t},
    {"scene": "航空出行", "risk": "航空意外", "insurance_type": "航空意外险", "level": "低",
     "reason": "航空意外概率极低，但这类保险保额高、保费便宜，适合作为基础保障",
     "match": lambda t, a: "飞机" in t},
    {"scene": "航空出行", "risk": "行李延误 / 行李丢失", "insurance_type": "行李延误险", "level": "低",
     "reason": "中转较多或天气异常时行李延误并不少见，延误期间购置必需品的支出可获得补偿",
     "match": lambda t, a: "飞机" in t},
    # ---- 交通：自驾 / 租车 ----
    {"scene": "自驾/租车出行", "risk": "交通事故 / 路况不熟", "insurance_type": "综合意外险", "level": "中",
     "reason": "异地驾驶对路况和交规不熟悉，长途疲劳驾驶风险高于日常，建议把综合意外险保额配足",
     "match": lambda t, a: ("自驾" in t or "租车" in t)},
    # ---- 交通：高铁（安全性高，综合意外险兜底，不设专项）----
    {"scene": "高铁出行", "risk": "车站及车厢内意外伤害", "insurance_type": "综合意外险", "level": "低",
     "reason": "高铁准点率和安全性都很高，综合意外险即可覆盖途中意外，无需额外专项保险",
     "match": lambda t, a: "高铁" in t},
    # ---- 基础保障：任何旅程恒命中 ----
    {"scene": "整个旅程", "risk": "日常意外伤害（跌倒、碰撞等）", "insurance_type": "综合意外险", "level": "中",
     "reason": "旅行期间长时间处于陌生环境，跌倒、碰撞等日常意外始终存在，综合意外险是基础配置",
     "match": lambda t, a: True},
    {"scene": "整个旅程", "risk": "突发疾病 / 意外医疗支出", "insurance_type": "旅行医疗险", "level": "中",
     "reason": "异地就医的挂号住院费用高、医保报销比例可能下降，旅行医疗险能覆盖突发医疗支出",
     "match": lambda t, a: True},
    # ---- 雪上活动 ----
    {"scene": "滑雪活动", "risk": "滑雪摔伤 / 运动意外", "insurance_type": "滑雪专项险", "level": "高",
     "reason": "滑雪属于高风险运动，普通意外险通常不承保，需要明确包含滑雪的专项保险",
     "match": lambda t, a: "滑雪" in a},
    {"scene": "滑冰活动", "risk": "滑冰摔伤", "insurance_type": "滑雪专项险", "level": "中",
     "reason": "冰面摔倒是最常见的滑冰意外，可能造成骨折或脑震荡，普通意外险通常不承保冰上运动",
     "match": lambda t, a: "滑冰" in a},
    {"scene": "雪地摩托", "risk": "雪地摩托碰撞 / 翻车", "insurance_type": "滑雪专项险", "level": "高",
     "reason": "雪地摩托速度快、雪况多变，碰撞与翻车风险高，且多数普通意外险将其列为免责运动",
     "match": lambda t, a: "雪地摩托" in a},
    # ---- 水上活动 ----
    {"scene": "潜水活动", "risk": "潜水意外 / 减压病", "insurance_type": "水上运动险", "level": "高",
     "reason": "潜水是高风险水下活动，耳气压伤、减压病等后果严重，务必确认保单明确承保潜水项目",
     "match": lambda t, a: "潜水" in a},
    {"scene": "冲浪活动", "risk": "冲浪受伤 / 溺水", "insurance_type": "水上运动险", "level": "中",
     "reason": "冲浪对体能和技巧要求较高，海浪与礁石都可能造成受伤，普通意外险通常不承保海上运动",
     "match": lambda t, a: "冲浪" in a},
    {"scene": "游泳活动", "risk": "游泳溺水 / 意外受伤", "insurance_type": "水上运动险", "level": "低",
     "reason": "开放水域游泳存在溺水风险，泳池湿滑摔倒也时有发生，可用低保费的水上运动险补充覆盖",
     "match": lambda t, a: "游泳" in a},
    {"scene": "漂流活动", "risk": "漂流落水 / 磕碰受伤", "insurance_type": "水上运动险", "level": "中",
     "reason": "漂流全程落水概率高，岩石磕碰可能造成外伤，建议确认保单将漂流列入保障范围",
     "match": lambda t, a: "漂流" in a},
    # ---- 户外活动 ----
    {"scene": "登山活动", "risk": "登山坠落 / 失温", "insurance_type": "户外运动险", "level": "中",
     "reason": "山地天气多变、路面湿滑，坠落与失温是登山的主要风险，建议选择含紧急救援的户外运动险",
     "match": lambda t, a: "登山" in a},
    {"scene": "徒步活动", "risk": "徒步扭伤 / 迷路", "insurance_type": "户外运动险", "level": "低",
     "reason": "长时间徒步容易扭伤脚踝，山区迷路可能需要救援，户外运动险通常包含救援保障",
     "match": lambda t, a: "徒步" in a},
    {"scene": "攀岩活动", "risk": "攀岩坠落", "insurance_type": "户外运动险", "level": "高",
     "reason": "攀岩属于高空极限运动，坠落后果严重，普通意外险基本不承保，需要专项户外保障",
     "match": lambda t, a: "攀岩" in a},
    {"scene": "蹦极", "risk": "蹦极装备 / 高空风险", "insurance_type": "户外运动险", "level": "高",
     "reason": "蹦极对装备和操作规范要求极高，通常被普通意外险列为免责，建议专项保障",
     "match": lambda t, a: "蹦极" in a},
    {"scene": "骑行活动", "risk": "骑行摔伤 / 交通事故", "insurance_type": "户外运动险", "level": "低",
     "reason": "骑行摔伤及与车辆碰撞的风险高于步行，建议为含骑行的旅程补充户外运动保障",
     "match": lambda t, a: "骑行" in a},
    # ---- 露营（C 表单新增活动，TS 契约暂无）----
    {"scene": "露营活动", "risk": "野外环境风险 / 受凉生病", "insurance_type": "户外运动险", "level": "低",
     "reason": "野外露营存在昼夜温差受凉、装备用火等风险，建议补充含露营场景的户外运动保障",
     "match": lambda t, a: "露营" in a},
]

# 保险类型全集（与 src/types 的 InsuranceType 对齐）
ALL_TYPES = [
    "航班延误险", "航班取消险", "航空意外险", "行李延误险",
    "综合意外险", "旅行医疗险", "滑雪专项险", "水上运动险", "户外运动险",
]

# 活动 → 专项保险（顾问话术用，与规则库映射一致）
ACTIVITY_SPECIALTY = {
    "滑雪": ("滑雪专项险", "高风险运动"),
    "滑冰": ("滑雪专项险", "冰上运动"),
    "雪地摩托": ("滑雪专项险", "高速雪上运动"),
    "潜水": ("水上运动险", "水下高风险活动"),
    "冲浪": ("水上运动险", "海上运动"),
    "游泳": ("水上运动险", "水上活动"),
    "漂流": ("水上运动险", "激流运动"),
    "登山": ("户外运动险", "山地运动"),
    "徒步": ("户外运动险", "长时间户外运动"),
    "攀岩": ("户外运动险", "高空极限运动"),
    "蹦极": ("户外运动险", "高空极限运动"),
    "骑行": ("户外运动险", "道路运动"),
    "露营": ("户外运动险", "野外活动"),
}


# ---------------------------------------------------------------------------
# 接口 ①：旅行风险分析
# ---------------------------------------------------------------------------


def analyze_trip(trip_info):
    """旅行计划 → 风险评估 + 保险需求清单。"""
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
    if any(r["level"] == "高" for r in risks):
        return "需重点关注"
    if any(r["level"] == "中" for r in risks):
        return "中等"
    return "较低"


def _build_summary(trip, risks, needs):
    if not risks:
        return "本次行程未识别到明显风险场景。如仍有顾虑，可保留综合意外险与旅行医疗险作为基础保障。"

    scenes = []
    for scene in dict.fromkeys(r["scene"] for r in risks):
        items = "、".join(r["risk"] for r in risks if r["scene"] == scene)
        scenes.append(f"{scene}（{items}）")

    route = f"{trip['departure']} → {trip['destination']}"
    if trip["duration"] > 0:
        route += f"（{trip['duration']} 天）"
    summary = f"{route}行程识别出 {len(risks)} 项风险：{'；'.join(scenes)}。建议配置：{'、'.join(needs)}。"

    high = sum(1 for r in risks if r["level"] == "高")
    if high:
        summary += f"其中 {high} 项为高风险，建议优先保证对应保障的保额。"
    if trip["budget"] > 0:
        summary += (
            f"你的预算为 ¥{_fmt_money(trip['budget'])}，"
            "可在保险组合页对比各公司产品并自由调整档位。"
        )
    return summary


# ---------------------------------------------------------------------------
# 接口 ②：AI 顾问聊天
# ---------------------------------------------------------------------------


def _b_products(insurance_type):
    """尝试读取 B 的在售产品（team_b_service.py 存在时）。

    A 对 B 只做尽力调用：B 未交付 / 接口异常时返回空列表，话术自动降级，
    绝不因 B 的问题导致聊天报错。
    """
    try:
        from importlib import import_module

        module = import_module("team_b_service")
        fn = getattr(module, "get_products", None)
        if not callable(fn):
            return []
        raw = fn(required_types=[insurance_type])
        if isinstance(raw, dict):
            raw = raw.get("products", [])
        return [p for p in raw if isinstance(p, dict)] if raw else []
    except Exception:
        return []


def _product_lines(products):
    lines = []
    for p in products:
        lines.append(
            f"· {p.get('company', '保险公司')}《{p.get('name', '未命名产品')}》"
            f"¥{_fmt_money(p.get('price', 0))}："
            f"意外医疗保额 {_fmt_money(p.get('medical_coverage', 0))}，"
            f"意外身故/伤残 {_fmt_money(p.get('death_coverage', p.get('accident_coverage', 0)))}"
        )
    return lines


def _find_type_in(text):
    for t in ALL_TYPES:
        if t in text or t.replace("专项险", "") in text:
            return t
    return None


def _greet_reply():
    return (
        "你好！我是 Beacon AI 保险顾问 ✨\n我可以帮你：\n"
        "· 解读保险条款（如“滑雪摔伤，普通意外险能赔吗？”）\n"
        "· 对比不同公司的产品\n"
        "· 解答理赔流程问题\n"
        "也可以直接告诉我你的旅行计划，我来帮你分析需要什么保障。"
    )


def _delay_claim_reply(trip):
    dest = f"往返{trip['destination']}的航班" if trip and trip.get("destination") else "你的航班"
    return (
        "航班延误险的理赔是全自动的，这也是 Beacon 的特色之一：\n"
        f"1. 购买后平台持续追踪{dest}状态；\n"
        "2. 一旦识别到延误达到赔付标准，系统自动发起理赔并通知你；\n"
        "3. 无需手动申请，赔付进展可在“理赔中心”实时查看。\n"
        "全程只有材料补充需要人工参与，其余由 AI 完成。"
    )


def _claims_reply():
    return (
        "理赔分两种情况：\n"
        "【自动理赔】航班延误险无需申请——平台自动识别、自动发起。\n"
        "【辅助理赔】受伤或就医类事故，在“理赔中心”按 5 步操作：\n"
        "1. 选择对应的保单；\n2. 上传医院诊断证明；\n3. 上传医疗费用发票；\n"
        "4. 补充病历/检查报告（涉及交通事故另附事故证明）；\n5. 提交申请。\n"
        "AI 会自动检查材料完整性、生成申请表并追踪进度；旅行结束后，平台还会主动提醒你可能遗漏的理赔权益。"
    )


def _exclusion_reply():
    return (
        "常见免责情形包括：专业竞赛、酒精影响、既往病症、承保范围外的高危活动（如无证驾驶、超出雪道等级）等。\n"
        "每款产品的免责条款不同，具体以产品卡片的“免责条款”为准。\n"
        "购买前建议把高风险活动告诉我，我帮你确认这些活动是否在承保范围内。"
    )


def _compare_reply(text):
    insurance_type = _find_type_in(text)
    if not insurance_type:
        return (
            "你想对比哪一类保险？目前平台在售的有：航班延误险、航空意外险、综合意外险、"
            "旅行医疗险、滑雪专项险、水上运动险、户外运动险等。\n"
            "例如可以问我：“三家公司的滑雪险哪个好？”"
        )
    lines = _product_lines(_b_products(insurance_type))
    if not lines:
        return (
            f"《{insurance_type}》的产品由队友 B 的产品库提供，当前暂未接入或暂无该类产品。\n"
            "你可以稍后再问，或先到保险组合页查看在售产品。"
        )
    return (
        f"为你对比平台在售的《{insurance_type}》：\n" + "\n".join(lines) + "\n"
        "选择建议：预算优先保高风险场景（保额优先），低风险场景选基础档即可。具体保障以保险合同条款为准。"
    )


def _activity_reply(text):
    activity = next((a for a in ACTIVITY_SPECIALTY if a in text), None)
    if not activity:
        return (
            "综合意外险承保日常意外伤害（跌倒、碰撞等），但通常把高风险运动列为免责。\n"
            "如果行程里有滑雪、潜水、登山这类活动，需要对应专项保险才承保。\n"
            "告诉我你的具体活动，我帮你确认能否承保。"
        )
    insurance_type, nature = ACTIVITY_SPECIALTY[activity]
    lines = _product_lines(_b_products(insurance_type))
    if lines:
        body = f"平台在售的《{insurance_type}》：\n" + "\n".join(lines) + "\n"
    else:
        body = f"这类保障对应《{insurance_type}》，在售产品可在保险组合页查看。\n"
    return (
        f"普通意外险通常不承保{activity}这类{nature}，需要明确把{activity}列入保障范围的产品。\n"
        + body
        + "注意：正规场所、非竞赛性质通常是这类保障的前提，具体以保险合同条款为准。"
    )


def _recommend_reply(trip):
    if not trip:
        return (
            "我还没有你的行程信息。请先创建旅行计划（出发地、目的地、日期、出行方式和活动），\n"
            "我会自动分析风险并生成一份保险需求清单，再帮你逐项讲解。"
        )
    assessment = analyze_trip(trip)
    detail = "\n".join(
        f"· [{r['level']}] {r['risk']} → 建议《{r['insurance_type']}》：{r['reason']}"
        for r in assessment["risks"]
    )
    route = f"{trip.get('departure', '')} → {trip.get('destination', '')}（{trip.get('duration', 0)} 天）"
    reply = f"根据你的{route}行程，建议配置以下 {len(assessment['needs'])} 类保障：\n{detail}\n"
    budget = float(trip.get("budget") or 0)
    if budget > 0:
        reply += f"预算 ¥{_fmt_money(budget)} 内可在保险组合页自由调整档位，高风险项优先保足保额。"
    else:
        reply += "可在保险组合页对比各公司产品并自由调整档位。"
    return reply


def _price_reply(trip):
    budget = float((trip or {}).get("budget") or 0)
    base = (
        "各类型产品价格在保险组合页实时显示，选择时总价自动计算。\n"
        "一般原则：高风险活动（滑雪、潜水等）的专项险优先配足，低风险场景选基础档即可，"
        "核心组合通常 ¥100 左右就能配齐。"
    )
    if budget > 0:
        return f"你的保险预算为 ¥{_fmt_money(budget)}。\n" + base
    return base


def _effective_reply(trip):
    if trip and trip.get("start_date"):
        return (
            f"保单在出发日期（{trip['start_date']}）生效，保障至返程日期（{trip['end_date']}）结束。\n"
            "购买成功后即可在“我的保单”查看电子保单。"
        )
    return "保单在你行程的出发日期生效、返程日期结束。购买成功后在“我的保单”查看电子保单。"


def _medical_reply():
    return (
        "旅行期间的突发疾病、意外医疗费用由《旅行医疗险》覆盖，异地就医的挂号、住院费用都能报销。\n"
        "如果还计划滑雪、登山等活动，运动产生的意外医疗需要专项险，普通医疗险不包含运动伤害。\n"
        "理赔时上传诊断证明、发票和病历即可，AI 会帮你检查材料完整性。"
    )


def _fallback_reply():
    return (
        "这个问题我还在学习中 😊 目前我最擅长解答：\n"
        "· 保险条款（“滑雪摔伤普通意外险能赔吗？”）\n"
        "· 产品对比（“哪家公司的滑雪险好？”）\n"
        "· 理赔流程（“延误了怎么理赔？”）\n"
        "换个方式试试，或告诉我你的旅行计划。"
    )


# 意图规则表：按优先级排列，第一条命中生效。
# 顺序即防截胡逻辑：延误理赔 → 通用理赔；产品对比 → 条款解释；推荐 → 活动条款。
QA_RULES = [
    (["你好", "您好", "嗨", "hi", "hello", "在吗"], None, lambda q, trip: _greet_reply()),
    (["延误", "取消"], ["理赔", "赔付", "申请"], lambda q, trip: _delay_claim_reply(trip)),
    (["理赔", "怎么申请", "赔付流程", "报销"], None, lambda q, trip: _claims_reply()),
    (["免责", "不赔", "除外"], None, lambda q, trip: _exclusion_reply()),
    (["对比", "哪个好", "哪家", "区别", "比较好", "推荐产品"], None, lambda q, trip: _compare_reply(q)),
    (["推荐", "需要买", "需要什么", "该买", "要买", "买什么保险", "配置什么"], None,
     lambda q, trip: _recommend_reply(trip)),
    (list(ACTIVITY_SPECIALTY) + ["综合意外险", "普通意外险"],
     ["赔", "承保", "保障", "条款", "范围", "覆盖", "保吗", "保什么"],
     lambda q, trip: _activity_reply(q)),
    (["多少钱", "价格", "保费", "贵不贵", "超预算", "预算够"], None, lambda q, trip: _price_reply(trip)),
    (["生效", "什么时候开始", "保障期", "有效期", "保单"], None, lambda q, trip: _effective_reply(trip)),
    (["生病", "感冒", "发烧", "住院", "医院", "医疗"], None, lambda q, trip: _medical_reply()),
]


def chat(question, trip_info=None):
    """AI 顾问聊天入口：question + 当前旅行计划（可为 None）→ 可展示的中文回复。

    回复不承诺赔付、不夸大风险；涉及条款结论时提示以保险合同为准。
    """
    q = (question or "").strip().lower()
    if not q:
        return _fallback_reply()

    trip = _normalize_trip(trip_info) if trip_info else None
    for any_keys, sub_keys, make_reply in QA_RULES:
        if any(k in q for k in any_keys) and (not sub_keys or any(k in q for k in sub_keys)):
            return make_reply(q, trip)
    return _fallback_reply()
