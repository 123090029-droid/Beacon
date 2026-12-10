from datetime import date, timedelta
from html import escape
import copy

import streamlit as st

from services.adapters import (
    analyze_trip, ask_agent, create_order, get_products, integration_status
)
from services.claims import create_claim


# 页面基础配置
st.set_page_config(
    page_title="AI Travel Insurance Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = ["首页", "AI 保险顾问", "保险组合", "我的保单", "理赔中心"]


def init_state():
    # 初始化跨页面共享数据
    defaults = {
        "page": "首页", "trip": None, "analysis": None,
        "selected_ids": [], "policies": [], "claims": [],
        "chat_history": [], "show_reminder": False,
        "reminder_message": "", "claim_policy": "", "clear_picks": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def go(page):
    # 页面按钮统一通过该函数跳转
    st.session_state.page = page


def money(value):
    try:
        return f"¥{float(value):,.0f}"
    except (TypeError, ValueError):
        return "以条款为准"


def selected_products(products):
    # 根据勾选状态和保额档位，整理最终组合
    result = []
    for product in products:
        pid = product["id"]
        if not st.session_state.get(f"pick_{pid}", pid in st.session_state.selected_ids):
            continue
        item = copy.deepcopy(product)
        options = item.get("coverage_options", [])
        if options:
            labels = [x.get("label", "默认保额") for x in options]
            label = st.session_state.get(f"cover_{pid}", labels[0])
            option = next((x for x in options if x.get("label") == label), options[0])
            item.update(option)
        result.append(item)
    return result


def page_title(eyebrow, title, subtitle):
    st.markdown(f"**{eyebrow}**")
    st.title(title)
    st.caption(subtitle)


def add_style():
    # 统一页面视觉风格
    st.markdown("""
    <style>
    .stApp {background:#F4F7FB;}
    .block-container {max-width:1240px;padding-top:1.5rem;}
    section[data-testid="stSidebar"] {background:#FFFFFF;}
    div[data-testid="stMetric"] {background:#FFFFFF;border:1px solid #E5EBF3;
      border-radius:14px;padding:12px 16px;}
    .hero {background:linear-gradient(115deg,#102E55,#2675B5);color:white;
      padding:28px;border-radius:20px;margin-bottom:18px;}
    .hero h1 {color:white;font-size:2rem;}
    .hero p {color:#E1ECF8;}
    .muted {color:#718096;font-size:.86rem;}
    .price {font-size:1.45rem;font-weight:800;color:#174878;}
    </style>
    """, unsafe_allow_html=True)


def sidebar():
    status = integration_status()
    with st.sidebar:
        st.markdown("## ✈ TRAVEL INSURE")
        st.caption("AI-POWERED TRAVEL INSURANCE")
        st.divider()
        current = st.session_state.page
        page = st.radio("功能导航", PAGES, index=PAGES.index(current))
        st.session_state.page = page
        st.divider()
        st.caption("模块连接状态")
        for name, connected in status.items():
            st.write(f"{'🟢' if connected else '🟡'} {name}")
        if not all(status.values()):
            st.caption("黄色表示尚未接入队友模块，当前使用演示逻辑。")


def render_home():
    page_title("SMART TRAVEL PROTECTION", "让每一次旅行，都有智能保障。",
               "告诉 AI 你的旅行计划，自动梳理风险、匹配保险，并集中管理保障服务。")
    st.markdown("""
    <div class="hero">
      <p>AI-POWERED TRAVEL INSURANCE PLATFORM</p>
      <h1>旅行保险，不必再自己做功课。</h1>
      <p>从旅行场景出发，让保险规划、产品比较和理赔服务跟随你的旅程。</p>
    </div>
    """, unsafe_allow_html=True)

    a, b, c = st.columns(3)
    a.metric("旅行计划", 1 if st.session_state.trip else 0)
    b.metric("模拟保单", len(st.session_state.policies))
    c.metric("理赔记录", len(st.session_state.claims))

    left, right = st.columns([1.4, 1])
    with left:
        st.subheader("开始规划你的旅行")
        if st.session_state.trip:
            trip = st.session_state.trip
            st.info(f"{trip['departure']} → {trip['destination']} · {trip['start_date']} 至 {trip['end_date']}")
        else:
            st.write("创建旅行计划后，AI 将根据交通方式、目的地和活动生成保险需求清单。")
        st.button("创建 / 修改旅行计划 →", type="primary",
                  on_click=go, args=("AI 保险顾问",), use_container_width=True)
    with right:
        st.subheader("产品核心能力")
        st.write("🧭 Smart Planning · 智能旅行保险规划")
        st.write("🛡️ Smart Matching · 多保险公司产品匹配")
        st.write("🧩 Flexible Portfolio · 自由组合")
        st.write("🧾 Smart Claims · 智能理赔")
        st.write("🔔 Proactive Protection · 主动理赔提醒")

    st.divider()
    st.subheader("旅行结束主动提醒")
    st.caption("正式产品可结合行程日期、保单责任和授权数据触发通知；当前提供手动模拟入口。")
    if st.button("模拟触发旅行结束提醒"):
        if not st.session_state.trip:
            st.warning("请先创建旅行计划。")
        else:
            st.session_state.show_reminder = True

    if st.session_state.show_reminder:
        trip = st.session_state.trip
        product_names = [
            p.get("name", "保险产品")
            for policy in st.session_state.policies
            for p in policy.get("products", [])
        ]
        st.warning(
            f"你的 {trip['destination']} 之旅已结束。请确认是否发生过航班延误或取消、"
            "运动受伤、意外就医等可能涉及保险责任的情况。"
        )
        if product_names:
            st.caption("本次演示记录中的保险产品：" + "、".join(product_names))
        x, y = st.columns(2)
        x.button("没有发生相关事故", on_click=lambda: st.session_state.update(
            show_reminder=False, reminder_message="已记录：用户确认没有需要申请理赔的事故。"))
        y.button("发生了事故，前往理赔", type="primary",
                 on_click=go, args=("理赔中心",))
        if st.session_state.reminder_message:
            st.success(st.session_state.reminder_message)


def show_analysis(result):
    st.subheader("旅行风险分析")
    st.info(f"整体提示：{result['risk_level']}。{result['summary']}")
    if not result["risks"]:
        st.warning("A 模块没有返回风险明细，请检查接口数据。")
    for risk in result["risks"]:
        with st.container(border=True):
            st.markdown(f"**{risk.get('scene', '旅行场景')}｜{risk.get('risk', '风险提示')}**")
            st.caption(
                f"风险程度：{risk.get('level', '待评估')}　·　"
                f"建议关注：{risk.get('insurance_type', '待匹配')}"
            )
            st.write(risk.get("reason", "请查看相关保险条款。"))
    if result["needs"]:
        st.write("**保险需求清单：** " + "、".join(result["needs"]))


def render_assistant():
    page_title("AI TRAVEL ASSISTANT", "AI 保险顾问",
               "填写旅行计划，或用自然语言描述行程；系统将生成场景风险和保险需求。")

    with st.form("trip_form"):
        st.subheader("① 创建旅行计划")
        st.caption("演示场景已预填：深圳 → 哈尔滨，5 天 4 晚，飞机出行，滑雪。")
        left, right = st.columns(2)
        with left:
            departure = st.text_input("出发城市", "深圳")
            destination = st.text_input("目的地", "哈尔滨")
            start = st.date_input("出发日期", date.today() + timedelta(days=14))
        with right:
            end = st.date_input("返程日期", date.today() + timedelta(days=18))
            transport = st.selectbox("出行方式", ["飞机", "高铁", "自驾", "轮船", "其他"])
            budget = st.number_input("保险预算（元）", min_value=0, value=100, step=10)
        activities = st.multiselect(
            "旅行活动",
            ["城市观光", "购物休闲", "滑雪", "滑冰", "潜水", "冲浪",
             "登山", "徒步", "攀岩", "骑行", "漂流", "露营"],
            default=["滑雪", "城市观光"],
        )
        description = st.text_area(
            "补充描述（可选）",
            placeholder="例如：主要去亚布力滑雪，往返乘坐飞机。",
        )
        submitted = st.form_submit_button("生成旅行风险分析 →", type="primary", use_container_width=True)

    if submitted:
        if not departure.strip() or not destination.strip():
            st.error("请填写出发城市和目的地。")
        elif end < start:
            st.error("返程日期不能早于出发日期。")
        else:
            trip = {
                "departure": departure.strip(), "destination": destination.strip(),
                "start_date": start.isoformat(), "end_date": end.isoformat(),
                "duration": (end - start).days + 1, "nights": (end - start).days,
                "transport": [transport], "activities": activities,
                "budget": float(budget), "description": description.strip(),
            }
            try:
                with st.spinner("正在分析旅行场景……"):
                    result = analyze_trip(trip)
                st.session_state.trip = trip
                st.session_state.analysis = result
                st.session_state.selected_ids = []
                st.session_state.clear_picks = True
                st.success("旅行计划和风险分析已更新。")
            except Exception as exc:
                st.error(f"A 模块调用失败：{exc}")

    if st.session_state.analysis:
        show_analysis(st.session_state.analysis)
        st.button("查看保险产品 →", type="primary", on_click=go, args=("保险组合",))

    st.divider()
    st.subheader("② 自然语言 AI 顾问")
    st.caption("正式接入后由 A 模块提供自然语言理解和保险条款解释。")
    with st.form("chat_form", clear_on_submit=True):
        question = st.text_input("向 AI 提问", placeholder="如果我在滑雪时摔伤，普通意外险能赔吗？")
        ask = st.form_submit_button("发送")
    if ask and question.strip():
        st.session_state.chat_history.append(("user", question.strip()))
        try:
            answer = ask_agent(question.strip(), st.session_state.trip)
        except Exception as exc:
            answer = f"AI 顾问暂时无法响应：{exc}"
        st.session_state.chat_history.append(("assistant", answer))
    for role, message in st.session_state.chat_history:
        with st.chat_message(role):
            st.write(message)


def product_card(product, recommended):
    pid = product["id"]
    with st.container(border=True):
        st.markdown(f"**{product['name']}**")
        st.caption(f"{product['company']} · {product['type']}")
        if product["type"] in recommended:
            st.caption("⭐ AI 建议关注")

        # 先选保额，再显示对应价格。
        options = product.get("coverage_options", [])
        price = product["price"]
        if options:
            labels = [x.get("label", "默认保额") for x in options]
            label = st.selectbox("可选保障额度", labels, key=f"cover_{pid}")
            option = next((x for x in options if x.get("label") == label), options[0])
            price = option.get("price", price)
        st.markdown(f'<div class="price">{money(price)}</div>', unsafe_allow_html=True)

        st.caption(
            f"意外医疗保额：{money(product.get('medical_coverage', 0))}　·　"
            f"意外身故保额：{money(product.get('death_coverage', 0))}"
        )
        st.checkbox("加入我的保险组合", key=f"pick_{pid}",
                    value=pid in st.session_state.selected_ids)
        with st.expander("查看保障责任、免责及理赔条件"):
            st.write("**保障范围**")
            for item in product["coverage"]:
                st.write(f"• {item}")
            st.write("**免责提示**")
            for item in product["exclusions"]:
                st.write(f"• {item}")
            st.write(f"**免赔额：** {product['deductible']}")
            st.write(f"**理赔条件：** {'；'.join(product['claim_conditions']) or '以条款为准'}")
            st.write(f"**保障生效：** {product['effective_time']}")


def render_portfolio():
    page_title("MY PORTFOLIO", "保险组合",
               "比较不同保险公司的产品，自主选择、替换和调整保障额度。")
    if not st.session_state.trip:
        st.warning("请先创建旅行计划，再查看与行程匹配的保险产品。")
        st.button("去创建旅行计划 →", on_click=go, args=("AI 保险顾问",))
        return

    trip = st.session_state.trip
    analysis = st.session_state.analysis or {}
    recommended = analysis.get("needs", [])
    st.info(f"当前行程：{trip['departure']} → {trip['destination']} · 预算 {money(trip['budget'])}")
    if recommended:
        st.write("**AI 建议关注：** " + "、".join(recommended))

    try:
        products = get_products()
    except Exception as exc:
        st.error(f"B 模块产品查询失败：{exc}")
        return
    if not products:
        st.warning("B 模块暂未返回产品。")
        return

    # 新旅行计划或完成购买后，统一清空旧勾选状态。
    if st.session_state.clear_picks:
        for product in products:
            st.session_state[f"pick_{product['id']}"] = False
        st.session_state.clear_picks = False

    companies = sorted({p["company"] for p in products})
    categories = sorted({p["type"] for p in products})
    c1, c2 = st.columns(2)
    company = c1.selectbox("保险公司", ["全部"] + companies)
    category = c2.multiselect("保险类型", categories, default=categories)
    visible = [
        p for p in products
        if (company == "全部" or p["company"] == company)
        and (not category or p["type"] in category)
    ]

    st.subheader(f"产品比较（{len(visible)} 款）")
    comparison = [{
        "保险公司": p["company"], "产品名称": p["name"], "类型": p["type"],
        "价格": p["price"], "意外医疗保额": p["medical_coverage"],
        "意外身故保额": p["death_coverage"], "免赔额": p["deductible"],
    } for p in visible]
    st.dataframe(comparison, use_container_width=True, hide_index=True)

    st.subheader("选择产品")
    for product in visible:
        product_card(product, recommended)

    # 汇总全部已选产品，避免筛选时误删其他类别的选择。
    chosen = selected_products(products)
    st.session_state.selected_ids = [p["id"] for p in chosen]
    total = sum(float(p["price"]) for p in chosen)
    st.divider()
    left, right = st.columns([2, 1])
    with left:
        st.subheader("我的旅行保险 Portfolio")
        if chosen:
            for p in chosen:
                st.write(f"• {p['name']} · {money(p['price'])}")
        else:
            st.caption("尚未选择产品。")
    with right:
        st.metric("已选产品", len(chosen))
        st.metric("组合总价", money(total))
        st.caption(f"预算：{money(trip['budget'])}")
        if total > trip["budget"]:
            st.warning("当前组合超过预算。")
        else:
            st.success("当前组合未超过预算。")

    if chosen:
        with st.form("purchase_form"):
            agree = st.checkbox("我已了解当前为模拟购买，不会真实扣款或生成保险合同。")
            buy = st.form_submit_button("确认保险组合，模拟一键购买", type="primary")
        if buy:
            if not agree:
                st.warning("请先确认模拟购买说明。")
            else:
                try:
                    order = create_order(chosen, trip)
                    st.session_state.policies.insert(0, order)
                    st.session_state.selected_ids = []
                    st.session_state.clear_picks = True
                    st.success("模拟订单已生成。")
                    go("我的保单")
                    st.rerun()
                except Exception as exc:
                    st.error(f"B 模块订单接口调用失败：{exc}")


def render_policies():
    page_title("MY POLICIES", "我的保单",
               "集中查看购买记录、保障期间、保险责任和理赔入口。")
    policies = st.session_state.policies
    if not policies:
        st.info("暂时没有保单。完成保险组合后，可在这里查看模拟购买结果。")
        st.button("去选择保险 →", on_click=go, args=("保险组合",))
        return

    for policy in policies:
        with st.container(border=True):
            st.markdown(f"**保单编号：{policy.get('policy_id', '待返回')}**")
            st.caption(f"订单编号：{policy.get('order_id', '—')} · {policy.get('status', '状态待同步')}")
            a, b, c = st.columns(3)
            a.metric("组合保费", money(policy.get("total_price", 0)))
            b.metric("生效日期", policy.get("start_date") or "待确认")
            c.metric("结束日期", policy.get("end_date") or "待确认")
            st.write("**保险产品**")
            for product in policy.get("products", []):
                st.write(f"• {product.get('company', '')} · {product.get('name', '')}")
            st.button("为该保单申请理赔 →", key=f"claim_{policy.get('policy_id')}",
                      on_click=lambda p=policy: st.session_state.update(
                          page="理赔中心", claim_policy=p.get("policy_id", "")))


def policy_options():
    # 生成理赔页面使用的保单选择项
    result = {}
    for policy in st.session_state.policies:
        pid = policy.get("policy_id", "未编号保单")
        result[pid] = policy
    return result


def render_claim_records():
    st.subheader("理赔记录与进度")
    if not st.session_state.claims:
        st.caption("暂无理赔记录。")
    for claim in st.session_state.claims:
        with st.container(border=True):
            st.markdown(f"**理赔编号：{claim['claim_id']}**")
            st.caption(f"{claim['mode']} · {claim['status']} · {claim['submitted_at']}")
            st.write(f"关联保单：{claim['policy_id']} · 事故类型：{claim['claim_type']}")
            st.write(f"事故时间：{claim['event_date']} · 地点：{claim['location'] or '未填写'}")
            st.write(claim["description"])
            if claim["materials"]:
                st.caption("材料文件：" + "、".join(claim["materials"]))


def render_claims():
    page_title("SMART CLAIMS", "理赔中心",
               "标准化事件可生成理赔线索；需要证明的事故可提交材料，最终责任由保险公司审核。")
    policies = policy_options()
    if not policies:
        st.info("请先生成一份模拟保单，再体验理赔流程。")
        st.button("去查看保险组合 →", on_click=go, args=("保险组合",))
        return

    tabs = st.tabs(["航班异常快速理赔（模拟）", "人工材料辅助理赔", "理赔记录"])
    with tabs[0]:
        st.subheader("航班延误 / 取消事件")
        st.caption("正式产品需要接入航班数据接口；当前由用户输入模拟航班状态，不会自动判定赔付责任。")
        labels = list(policies)
        default = labels.index(st.session_state.claim_policy) if st.session_state.claim_policy in labels else 0
        policy_id = st.selectbox("关联保单", labels, index=default, key="flight_policy")
        flight_no = st.text_input("航班号（演示）", placeholder="例如：CA1234")
        event = st.selectbox("航班状态", ["延误", "取消"])
        delay_minutes = st.number_input("延误时长（分钟；取消可填 0）", min_value=0, value=0, step=15)
        confirm = st.checkbox("我确认以上航班信息与本次行程一致。")
        if st.button("生成航班异常理赔线索", type="primary"):
            if not flight_no.strip() or not confirm:
                st.error("请填写航班号并确认信息。")
            else:
                claim = create_claim(
                    policy_id, f"航班{event}",
                    f"航班 {flight_no.strip()} 状态：{event}；延误时长：{delay_minutes} 分钟。"
                    "该记录仅为模拟线索，是否符合赔付条件需按保单条款及保险公司审核。",
                    date.today(), "", [], mode="自动识别流程演示",
                )
                st.session_state.claims.insert(0, claim)
                st.success(f"已生成理赔线索：{claim['claim_id']}")

    with tabs[1]:
        st.subheader("运动受伤、突发疾病及其他事故")
        st.caption("材料完整性提示为表单规则演示，不是 OCR 或 AI 医疗材料识别。")
        with st.form("assisted_claim_form"):
            policy_id = st.selectbox("关联保单", list(policies), key="assist_policy")
            event_type = st.selectbox(
                "事故类型", ["滑雪 / 运动受伤", "突发疾病就医", "交通事故", "其他意外"],
                key="assist_event",
            )
            event_date = st.date_input("事故发生日期", date.today(), key="assist_date")
            location = st.text_input("事故地点", key="assist_location")
            description = st.text_area("事故经过及费用情况", key="assist_description")
            diagnosis = st.file_uploader("诊断证明", type=["pdf", "png", "jpg", "jpeg"], key="diag")
            invoice = st.file_uploader("医疗费用发票", type=["pdf", "png", "jpg", "jpeg"], key="invoice")
            medical = st.file_uploader("病历 / 检查报告", type=["pdf", "png", "jpg", "jpeg"], key="medical")
            accident = st.file_uploader("事故证明（如适用）", type=["pdf", "png", "jpg", "jpeg"], key="accident")
            submit = st.form_submit_button("检查材料并提交模拟申请", type="primary")

        if submit:
            required = [diagnosis, invoice, medical]
            missing = [name for name, file in zip(
                ["诊断证明", "医疗费用发票", "病历 / 检查报告"], required) if file is None]
            if event_type == "交通事故" and accident is None:
                missing.append("事故证明")
            if not description.strip():
                missing.append("事故经过")
            if missing:
                st.error("还需要补充：" + "、".join(missing))
            else:
                uploads = [f.name for f in [diagnosis, invoice, medical, accident] if f is not None]
                claim = create_claim(
                    policy_id, event_type, description.strip(), event_date,
                    location.strip(), uploads, mode="AI 辅助理赔流程演示",
                )
                st.session_state.claims.insert(0, claim)
                st.success(f"材料已登记，生成模拟理赔申请：{claim['claim_id']}")
                st.info("当前仅做材料清单检查和记录，不会识别文件内容或提交给保险公司。")

    with tabs[2]:
        render_claim_records()


def main():
    # 主程序：初始化、导航，再渲染对应页面
    init_state()
    add_style()
    sidebar()
    page = st.session_state.page
    if page == "首页":
        render_home()
    elif page == "AI 保险顾问":
        render_assistant()
    elif page == "保险组合":
        render_portfolio()
    elif page == "我的保单":
        render_policies()
    else:
        render_claims()

    st.divider()
    st.caption("Demo 声明：产品、价格、保单、航班事件和理赔记录均为模拟数据；不构成真实投保、承保或赔付承诺。")


if __name__ == "__main__":
    main()
