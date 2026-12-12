from datetime import date, timedelta
from html import escape
import copy

import streamlit as st

from services.adapters import (
    analyze_trip, ask_agent, create_order, get_products, integration_status
)
from services.claims import create_claim


# Page config
st.set_page_config(
    page_title="Beacon · Explore Freely. Stay Protected.",
    page_icon="🗼",
    layout="wide",
    initial_sidebar_state="expanded",
)

BRAND = "🗼 Beacon"
SLOGAN = "Explore Freely. Stay Protected."

PAGES = ["Home", "Create Trip Plan", "Portfolio", "My Policies", "Claims"]

# Demo payout account suffix (fixed for the prototype demo experience)
ACCOUNT_SUFFIX = "••4821"

# Claim adjudication thresholds, aligned with B's product terms ("Pays from 2-hour delay")
DELAY_PAYOUT_THRESHOLD_MIN = 120


def init_state():
    defaults = {
        "page": "Home", "trip": None, "analysis": None,
        "selected_ids": [], "policies": [], "claims": [],
        "chat_history": [], "show_reminder": False,
        "reminder_message": "", "claim_policy": "", "clear_picks": False,
        "flight_payout": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def go(page):
    st.session_state.page = page


def money(value):
    try:
        return f"CNY {float(value):,.0f}"
    except (TypeError, ValueError):
        return "As per policy terms"


def selected_products(products):
    # Assemble the final portfolio from checkbox state and coverage tiers
    result = []
    for product in products:
        pid = product["id"]
        if not st.session_state.get(f"pick_{pid}", pid in st.session_state.selected_ids):
            continue
        item = copy.deepcopy(product)
        options = item.get("coverage_options", [])
        if options:
            labels = [x.get("label", "Default tier") for x in options]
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
    st.markdown("""
    <style>
    /* ============ Beacon palette (team decision) ============
       Yellow = the lighthouse beam: action & highlight components.
       Purple = the tower: structural color (brand, hero, text emphasis).
       Background: neutral light gray. No other hues on the page. */
    :root {
      --beacon-yellow: #F7B500;      /* primary accent — lighthouse beam */
      --beacon-amber: #FFD34D;       /* light highlight — hovers, slogan */
      --beacon-gold: #E09E00;        /* pressed / border tone */
      --beacon-purple: #4B2E83;      /* structural primary */
      --beacon-purple-deep: #3D1F73; /* darkest — hero, price, button text */
      --beacon-purple-2: #7A4FBF;    /* gradient partner */
    }
    .stApp {background:#F5F6F8;}
    .block-container {max-width:1280px;padding-top:1.5rem;}
    section[data-testid="stSidebar"] {background:#FFFFFF;
      border-right:3px solid var(--beacon-yellow);}
    div[data-testid="stMetric"] {background:#FFFFFF;border:1px solid #E7E7EF;
      border-radius:14px;padding:12px 16px;}

    /* Brand wordmark */
    .brand {font-size:1.35rem;font-weight:800;color:var(--beacon-purple);letter-spacing:.4px;}
    .brand-sub {color:#8A8A99;font-size:.72rem;letter-spacing:.24rem;}

    /* Hero: purple base, yellow kicker + slogan, corner beam glow */
    .hero {background:linear-gradient(115deg,#3D1F73,#7A4FBF);color:white;
      padding:30px 34px;border-radius:20px;margin-bottom:18px;
      box-shadow:0 6px 24px rgba(247,181,0,.25);overflow:hidden;position:relative;}
    .hero::after {content:"";position:absolute;right:-60px;top:-60px;width:220px;height:220px;
      border-radius:50%;background:radial-gradient(circle,rgba(247,181,0,.35),transparent 70%);}
    .hero .kicker {color:var(--beacon-amber);font-size:.8rem;letter-spacing:.22rem;}
    .hero h1 {color:white;font-size:2.1rem;margin:.4rem 0 .2rem;}
    .hero .slogan {color:var(--beacon-amber);font-size:1.05rem;font-style:italic;margin:0 0 .8rem;
      font-weight:600;}
    .hero p {color:#E6DCF7;font-size:.95rem;}

    .muted {color:#718096;font-size:.86rem;}
    .price {font-size:1.45rem;font-weight:800;color:var(--beacon-purple-deep);}

    /* Payout card: purple base with the yellow beam ribbon */
    .payout {background:linear-gradient(115deg,#3D1F73,#5B34A8);color:white;
      border-radius:18px;padding:22px 26px;margin:10px 0;
      border-left:6px solid var(--beacon-yellow);}
    .payout .label {color:#CDB8F0;font-size:.8rem;letter-spacing:.18rem;}
    .payout .amount {color:var(--beacon-amber);font-size:1.9rem;font-weight:800;margin:.35rem 0;}
    .payout p {color:#E4DAF6;font-size:.92rem;margin:.15rem 0;}

    /* ---- Streamlit component overrides ---- */
    /* Primary buttons — yellow with deep purple text */
    .stButton > button[kind="primary"] {
      background-color: var(--beacon-yellow); color: var(--beacon-purple-deep);
      border:1px solid var(--beacon-gold); font-weight:700; border-radius:10px;}
    .stButton > button[kind="primary"]:hover {
      background-color: var(--beacon-amber); border-color: var(--beacon-yellow);}
    .stButton > button[kind="primary"]:focus {
      box-shadow: 0 0 0 3px rgba(247,181,0,.35); border-color: var(--beacon-gold);}

    .stCheckbox > label {font-weight:600;}

    /* Tabs — active tab: purple text + yellow underline */
    .stTabs [data-baseweb="tab"] {font-weight:600;}
    .stTabs [data-baseweb="tab-highlight"] {background-color: var(--beacon-yellow);}
    .stTabs [aria-selected="true"] {color:var(--beacon-purple);}

    /* Notifications (info/success/warning/error) unified into the palette:
       soft yellow panel, deep purple text, yellow beam on the left */
    div[data-testid="stNotificationContent"] {
      background-color:#FFF8E1 !important;
      color:var(--beacon-purple-deep) !important;
      border-left:4px solid var(--beacon-yellow);}

    /* Sidebar nav radio — active item */
    section[data-testid="stSidebar"] .stRadio > div[role="radiogroup"] > label[data-checked="true"] {
      color:var(--beacon-purple);font-weight:700;}
    </style>
    """, unsafe_allow_html=True)


def sidebar():
    status = integration_status()
    with st.sidebar:
        st.markdown(f'<div class="brand">{BRAND}</div>', unsafe_allow_html=True)
        st.markdown('<div class="brand-sub">AI-POWERED TRAVEL INSURANCE</div>',
                    unsafe_allow_html=True)
        st.divider()
        current = st.session_state.page
        page = st.radio("Navigation", PAGES, index=PAGES.index(current), label_visibility="collapsed")
        st.session_state.page = page
        st.divider()
        st.caption("Modules")
        labels = {"A 风险规划": "Risk Engine", "A 聊天顾问": "Advisor", "B 产品数据": "Catalog", "B 订单接口": "Checkout"}
        for name, connected in status.items():
            st.write(f"{'🟢' if connected else '🟡'} {labels.get(name, name)}")


def render_home():
    page_title("SMART TRAVEL PROTECTION", "Insurance that follows your trip.",
               "Tell Beacon your travel plan — AI maps the risks, matches the coverage, and watches your policies end to end.")
    st.markdown(f"""
    <div class="hero">
      <p class="kicker">BEACON · AI-POWERED TRAVEL INSURANCE</p>
      <h1>{SLOGAN}</h1>
      <p class="slogan">Stop studying insurance policies. Just plan your trip — Beacon plans the protection.</p>
      <p>From risk analysis to one-click cover to proactive claim reminders,
      your protection travels with you.</p>
    </div>
    """, unsafe_allow_html=True)

    a, b, c = st.columns(3)
    a.metric("Trip plans", 1 if st.session_state.trip else 0)
    b.metric("Active policies", len(st.session_state.policies))
    c.metric("Claims filed", len(st.session_state.claims))

    left, right = st.columns([1.4, 1])
    with left:
        st.subheader("Plan your next trip")
        if st.session_state.trip:
            trip = st.session_state.trip
            st.info(f"{trip['departure']} → {trip['destination']} · {trip['start_date']} to {trip['end_date']}")
        else:
            st.write("Create a trip plan and AI will turn it into a personalized insurance checklist.")
        st.button("Create / update trip plan →", type="primary",
                  on_click=go, args=("Create Trip Plan",), use_container_width=True)
    with right:
        st.subheader("What Beacon does")
        st.write("🧭 Smart Planning — AI reads your itinerary and plans coverage")
        st.write("🛡️ Smart Matching — one catalog across multiple insurers")
        st.write("🧩 Flexible Portfolio — pick, swap and tune tiers freely")
        st.write("🧾 Smart Claims — automatic payouts where data can verify")
        st.write("🔔 Proactive Protection — we remind you about benefits you forgot")

    st.divider()
    st.subheader("Just back from your trip?")
    st.caption("Beacon checks your trip and reminds you about benefits you might have forgotten.")
    if st.button("Check my trip for claim opportunities"):
        if not st.session_state.trip:
            st.warning("Create a trip plan first.")
        else:
            st.session_state.show_reminder = True

    if st.session_state.show_reminder:
        trip = st.session_state.trip
        product_names = [
            p.get("name", "insurance products")
            for policy in st.session_state.policies
            for p in policy.get("products", [])
        ]
        st.warning(
            f"Your trip to {trip['destination']} has ended. Did any of these happen along the way — "
            "flight delays or cancellations, injuries on the slopes, unexpected medical bills, "
            "or anything else that might be covered?"
        )
        if product_names:
            st.caption("Covered on this trip: " + ", ".join(product_names))
        x, y = st.columns(2)
        x.button("Nothing happened", on_click=lambda: st.session_state.update(
            show_reminder=False, reminder_message="Noted — glad the trip went smoothly!"))
        y.button("Something happened — take me to claims", type="primary",
                 on_click=go, args=("Claims",))
        if st.session_state.reminder_message:
            st.success(st.session_state.reminder_message)


def show_analysis(result):
    st.subheader("Trip risk analysis")
    st.info(f"Overall risk: {result['risk_level']}. {result['summary']}")
    if not result["risks"]:
        st.warning("The risk engine returned no scenario details — check the module data.")
    for risk in result["risks"]:
        with st.container(border=True):
            st.markdown(f"**{risk.get('scene', 'Scenario')}｜{risk.get('risk', 'Risk')}**")
            st.caption(
                f"Risk level: {risk.get('level', 'To assess')}　·　"
                f"Suggested coverage: {risk.get('insurance_type', 'To match')}"
            )
            st.write(risk.get("reason", "See the relevant policy terms."))
    if result["needs"]:
        st.write("**Coverage checklist:** " + ", ".join(result["needs"]))


def _handle_suggestion(insurance_type):
    """Apply an advisor suggestion in context.

    On the Portfolio page the base product of that type is added to the
    portfolio immediately (direct feedback — swap it right below). From any
    other page we hop to the Portfolio with the category highlighted.
    """
    if st.session_state.page == "Portfolio":
        try:
            products = get_products()
        except Exception:
            products = []
        prod = next((p for p in products if p["type"] == insurance_type), None)
        if prod:
            st.session_state[f"pick_{prod['id']}"] = True
            st.session_state.last_added = f"{prod['name']} ({insurance_type})"
        st.rerun()
    st.session_state.pending_suggestions = sorted(
        set(st.session_state.get("pending_suggestions", []) + [insurance_type]))
    go("Portfolio")
    st.rerun()


def chat_panel():
    """The persistent advisor chat — shared by the AI Advisor and Portfolio pages.

    Contextual behavior: on the Portfolio page the suggestion quick-buttons
    add products directly; elsewhere they navigate. Already-covered types are
    filtered out of the quick-buttons.
    """
    st.subheader("Chat with your advisor")
    try:
        from llm_advisor import llm_available
        if llm_available():
            st.caption("🧠 LLM mode — open-ended questions welcome.")
        else:
            st.caption("🧭 Rule mode — add a GLM API key for free-form chat.")
    except Exception:
        pass
    st.caption("Ask anything — what you need for the trip, how companies' products "
               "differ, what a policy term means, or how claims work.")

    # Types already in the portfolio shouldn't be re-offered
    already_picked = set()
    try:
        for p in get_products():
            if st.session_state.get(f"pick_{p['id']}", p["id"] in st.session_state.selected_ids):
                already_picked.add(p["type"])
    except Exception:
        pass

    last_added = st.session_state.pop("last_added", None)
    if last_added:
        st.success(f"Added **{last_added}** to your portfolio — base tier selected; "
                   "swap it for another product below if you prefer.")

    # Welcome bubble before any conversation; history renders as bubbles below.
    # History entries are (role, text, suggested_types); older 2-tuples render too.
    if not st.session_state.chat_history:
        with st.chat_message("assistant", avatar="🗼"):
            st.write("Hello! I'm Beacon, your travel insurance advisor 😊\n\n"
                     "Ask me anything about insurance for your trip — coverage, policy wording, "
                     "which products suit you, or how claims work.")

    for idx, entry in enumerate(st.session_state.chat_history):
        role, message = entry[0], entry[1]
        suggested = entry[2] if len(entry) > 2 else []
        suggested = [t for t in suggested if t not in already_picked]
        with st.chat_message(role, avatar="🗼" if role == "assistant" else "🧭"):
            st.write(message)
            # Quick actions: agree with a recommendation in one click
            if role == "assistant" and suggested:
                st.caption("Suggested coverage you don't have yet:")
                for t in suggested:
                    if st.button(f"＋ Add {t}", key=f"sug_{idx}_{t}"):
                        _handle_suggestion(t)

    question = st.chat_input(
        "Ask about coverage, terms or claims…",
    )
    if question and question.strip():
        st.session_state.chat_history.append(("user", question.strip()))
        try:
            from team_a_service import chat_with_history
            answer, suggested = chat_with_history(
                question.strip(),
                [(r, m) for r, m, *rest in st.session_state.chat_history[:-1]],
                trip_info=st.session_state.trip,
            )
        except Exception:
            answer, suggested = "The advisor couldn't respond just now.", []
        st.session_state.chat_history.append(("assistant", answer, suggested))
        st.rerun()


def render_assistant():
    page_title("PLAN YOUR TRIP", "Create Trip Plan",
               "Plan your trip on the left — chat with your advisor on the right.")

    left, right = st.columns([1.05, 1])

    # ---------------- Left: trip planner ----------------
    with left:
        with st.form("trip_form"):
            st.subheader("① Create trip plan")
            st.caption("Example trip is pre-filled: Shenzhen → Harbin, 5 days, by air, skiing.")
            l, r = st.columns(2)
            with l:
                departure = st.text_input("From", "Shenzhen", placeholder="e.g. Shenzhen")
                destination = st.text_input("To", "Harbin", placeholder="e.g. Harbin")
                start = st.date_input("Departure", date.today() + timedelta(days=14))
            with r:
                end = st.date_input("Return", date.today() + timedelta(days=18))
                transport = st.selectbox("Transport", ["Flight", "High-Speed Rail", "Self-Drive", "Ferry", "Other"])
                budget = st.number_input("Insurance budget (CNY)", min_value=0, value=100, step=10)
            activities = st.multiselect(
                "Activities",
                ["City Sightseeing", "Shopping", "Skiing", "Ice Skating", "Diving", "Surfing",
                 "Mountain Climbing", "Hiking", "Rock Climbing", "Cycling", "River Rafting", "Camping"],
                default=["Skiing", "City Sightseeing"],
            )
            description = st.text_area(
                "Anything else about the trip? (optional)",
                placeholder="e.g. Mainly skiing at Yabuli; round trip by air.",
            )
            submitted = st.form_submit_button("Analyze my trip →", type="primary", use_container_width=True)

        if submitted:
            if not departure.strip() or not destination.strip():
                st.error("Please fill in both cities.")
            elif end < start:
                st.error("Return date can't be earlier than departure.")
            else:
                trip = {
                    "departure": departure.strip(), "destination": destination.strip(),
                    "start_date": start.isoformat(), "end_date": end.isoformat(),
                    "duration": (end - start).days + 1, "nights": (end - start).days,
                    "transport": [transport], "activities": activities,
                    "budget": float(budget), "description": description.strip(),
                }
                try:
                    with st.spinner("Analyzing your trip scenarios…"):
                        result = analyze_trip(trip)
                    st.session_state.trip = trip
                    st.session_state.analysis = result
                    st.session_state.selected_ids = []
                    st.session_state.clear_picks = True
                    st.success("Trip plan updated — risk analysis is ready on the right and below.")
                except Exception as exc:
                    st.error(f"Risk engine call failed: {exc}")

        if st.session_state.analysis:
            show_analysis(st.session_state.analysis)
            st.button("Compare insurance products →", type="primary",
                      on_click=go, args=("Portfolio",))

    # ---------------- Right: chat advisor (ChatGPT-style) ----------------
    with right:
        chat_panel()


def product_card(product, recommended):
    pid = product["id"]
    with st.container(border=True):
        st.markdown(f"**{product['name']}**")
        st.caption(f"{product['company']} · {product['type']}")
        if product["type"] in recommended:
            st.caption("🗼 Suggested by AI")

        # Pick the coverage tier first, price follows.
        options = product.get("coverage_options", [])
        price = product["price"]
        if options:
            labels = [x.get("label", "Default tier") for x in options]
            label = st.selectbox("Coverage tier", labels, key=f"cover_{pid}")
            option = next((x for x in options if x.get("label") == label), options[0])
            price = option.get("price", price)
        st.markdown(f'<div class="price">{money(price)}</div>', unsafe_allow_html=True)

        st.caption(
            f"Medical sum insured: {money(product.get('medical_coverage', 0))}　·　"
            f"Accidental death & disability: {money(product.get('death_coverage', 0))}"
        )
        st.checkbox("Add to my portfolio", key=f"pick_{pid}",
                    value=pid in st.session_state.selected_ids)
        with st.expander("Coverage, exclusions and claim requirements"):
            st.write("**Covered**")
            for item in product["coverage"]:
                st.write(f"• {item}")
            st.write("**Exclusions**")
            for item in product["exclusions"]:
                st.write(f"• {item}")
            st.write(f"**Deductible:** {product['deductible']}")
            st.write(f"**Claim requirements:** {'; '.join(product['claim_conditions']) or 'As per policy terms'}")
            st.write(f"**Effective:** {product['effective_time']}")


def render_portfolio():
    page_title("MY PORTFOLIO", "Insurance Portfolio",
               "Compare products across insurers, pick your own mix, and tune coverage tiers.")
    if not st.session_state.trip:
        st.warning("Create a trip plan first — products shown here match your itinerary.")
        st.button("Go to trip planning →", on_click=go, args=("Create Trip Plan",))
        return

    trip = st.session_state.trip
    analysis = st.session_state.analysis or {}
    recommended = analysis.get("needs", [])
    st.info(f"Current trip: {trip['departure']} → {trip['destination']} · budget {money(trip['budget'])}")
    if recommended:
        st.write("**AI suggests:** " + ", ".join(recommended))

    try:
        products = get_products()
    except Exception as exc:
        st.error(f"Catalog query failed: {exc}")
        return
    if not products:
        st.warning("No products returned.")
        return

    # Clear stale picks when a new trip plan is created or a purchase completes.
    if st.session_state.clear_picks:
        for product in products:
            st.session_state[f"pick_{product['id']}"] = False
        st.session_state.clear_picks = False

    companies = sorted({p["company"] for p in products})
    categories = sorted({p["type"] for p in products})
    c1, c2 = st.columns(2)
    company = c1.selectbox("Insurer", ["All"] + companies)

    # Suggestions carried over from the AI advisor chat: filter the view down
    # to the suggested categories and highlight them for this visit.
    pending = st.session_state.get("pending_suggestions", [])
    if pending:
        valid_pending = [t for t in pending if t in categories]
        if valid_pending:
            st.success("From your chat with the advisor — pick a product for: "
                       + ", ".join(f"**{t}**" for t in valid_pending))
            category = c2.multiselect("Insurance type", categories, default=valid_pending)
        else:
            st.session_state.pending_suggestions = []
            category = c2.multiselect("Insurance type", categories, default=categories)
    else:
        category = c2.multiselect("Insurance type", categories, default=categories)
    visible = [
        p for p in products
        if (company == "All" or p["company"] == company)
        and (not category or p["type"] in category)
    ]

    # Two-pane layout: shopping flow on the left, the advisor always at hand on the right.
    shop_col, chat_col = st.columns([2.05, 1], gap="large")

    with shop_col:
        st.subheader(f"Compare products ({len(visible)})")
        comparison = [{
            "Insurer": p["company"], "Product": p["name"], "Type": p["type"],
            "Price": p["price"], "Medical": p["medical_coverage"],
            "Death & disability": p["death_coverage"], "Deductible": p["deductible"],
        } for p in visible]
        st.dataframe(comparison, use_container_width=True, hide_index=True)

        st.subheader("Choose your products")
        for product in visible:
            product_card(product, recommended)

        # Sum over every selected product so filtering never drops other categories.
        chosen = selected_products(products)
        st.session_state.selected_ids = [p["id"] for p in chosen]
        total = sum(float(p["price"]) for p in chosen)
        st.divider()

        st.subheader("My travel insurance portfolio")
        if chosen:
            for p in chosen:
                st.write(f"• {p['name']} · {money(p['price'])}")
        else:
            st.caption("Nothing selected yet.")
        m1, m2, m3 = st.columns(3)
        m1.metric("Products", len(chosen))
        m2.metric("Total", money(total))
        m3.metric("Budget", money(trip["budget"]))
        if total > trip["budget"]:
            st.warning("Over budget — consider a lower tier on low-risk items.")
        else:
            st.success("Within budget.")

        if chosen:
            with st.form("purchase_form"):
                agree = st.checkbox("I have read the relevant terms and agree to the insurance portfolio above.")
                buy = st.form_submit_button("Confirm portfolio & purchase", type="primary")
            if buy:
                if not agree:
                    st.warning("Please confirm you have read and agreed to the terms before purchasing.")
                else:
                    try:
                        order = create_order(chosen, trip)
                        st.session_state.policies.insert(0, order)
                        st.session_state.selected_ids = []
                        st.session_state.clear_picks = True
                        st.session_state.pending_suggestions = []
                        st.success("Order placed — your policies are ready.")
                        go("My Policies")
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Checkout failed: {exc}")

    with chat_col:
        chat_panel()


def render_policies():
    page_title("MY POLICIES", "My Policies",
               "All your cover in one place — policy numbers, coverage period, and one-tap claims.")
    policies = st.session_state.policies
    if not policies:
        st.info("No policies yet. Build a portfolio and it will show up here.")
        st.button("Choose insurance →", on_click=go, args=("Portfolio",))
        return

    for policy in policies:
        with st.container(border=True):
            st.markdown(f"**Policy {policy.get('policy_id', 'pending')}**")
            st.caption(f"Order {policy.get('order_id', '—')} · {policy.get('status', 'Status pending')}")
            a, b, c = st.columns(3)
            a.metric("Premium", money(policy.get("total_price", 0)))
            b.metric("Start date", policy.get("start_date") or "TBD")
            c.metric("End date", policy.get("end_date") or "TBD")
            st.write("**Products on this policy**")
            for product in policy.get("products", []):
                st.write(f"• {product.get('company', '')} · {product.get('name', '')}")
            st.button("File a claim on this policy →", key=f"claim_{policy.get('policy_id')}",
                      on_click=lambda p=policy: st.session_state.update(
                          page="Claims", claim_policy=p.get("policy_id", "")))


def policy_options():
    result = {}
    for policy in st.session_state.policies:
        pid = policy.get("policy_id", "unnumbered policy")
        result[pid] = policy
    return result


def render_claim_records():
    st.subheader("Claim history")
    if not st.session_state.claims:
        st.caption("No claims filed yet.")
    for claim in st.session_state.claims:
        with st.container(border=True):
            st.markdown(f"**Claim {claim['claim_id']}**")
            st.caption(f"{claim['mode']} · {claim['status']} · {claim['submitted_at']}")
            st.write(f"Policy: {claim['policy_id']} · Incident: {claim['claim_type']}")
            st.write(f"When: {claim['event_date']} · Where: {claim['location'] or 'not specified'}")
            st.write(claim["description"])
            if claim["materials"]:
                st.caption("Documents: " + ", ".join(claim["materials"]))


def show_payout(amount, claim_ref):
    """The automatic-payout result card, shown after a verified flight event."""
    st.markdown(f"""
    <div class="payout">
      <p class="label">CLAIM APPROVED — AUTOMATIC PAYOUT</p>
      <p class="amount">{money(amount)}</p>
      <p>Claim approved. CNY {float(amount):,.0f} has been credited to your account ending in {ACCOUNT_SUFFIX}.</p>
      <p>Claim reference: {claim_ref} · Payout method: instant bank credit</p>
    </div>
    """, unsafe_allow_html=True)


def render_claims():
    page_title("SMART CLAIMS", "Claims Center",
               "Verified events pay out automatically. Everything else gets an AI-guided checklist.")
    policies = policy_options()
    if not policies:
        st.info("Purchase a policy first, then come back to experience the claims flow.")
        st.button("Go to the portfolio →", on_click=go, args=("Portfolio",))
        return

    tabs = st.tabs(["Flight disruption (automatic)", "Assisted claim", "Claim history"])
    with tabs[0]:
        st.subheader("Flight delay / cancellation")
        st.caption("Beacon tracks your covered flights. Confirm the disruption below — matching claims are paid out instantly.")
        labels = list(policies)
        default = labels.index(st.session_state.claim_policy) if st.session_state.claim_policy in labels else 0
        policy_id = st.selectbox("Policy", labels, index=default, key="flight_policy")
        policy = policies[policy_id]
        flight_no = st.text_input("Flight number", placeholder="e.g. ZH9615 (Shenzhen → Harbin)")
        event = st.selectbox("Flight status", ["Delayed", "Cancelled"])
        delay_minutes = st.number_input("Delay duration (minutes; 0 if cancelled)",
                                        min_value=0, value=0, step=15)
        confirm = st.checkbox("I confirm this matches my itinerary.")
        if st.button("Submit flight event & check for payout", type="primary"):
            if not flight_no.strip() or not confirm:
                st.error("Please fill in the flight number and confirm the details.")
            else:
                products = policy.get("products", [])
                if event == "Delayed":
                    cover = next((p for p in products
                                  if p.get("type") == "Flight Delay Insurance"), None)
                    if cover is None:
                        st.warning("This policy doesn't include flight delay coverage. "
                                   "The AI advisor can help you add it before your next flight.")
                    elif delay_minutes < DELAY_PAYOUT_THRESHOLD_MIN:
                        st.info(f"Your policy pays from a {DELAY_PAYOUT_THRESHOLD_MIN // 60}-hour delay. "
                                f"A {delay_minutes}-minute delay doesn't meet the threshold — "
                                "no payout is due, and no claim will be filed.")
                    else:
                        amount = float(cover.get("amount", 0) or 0)
                        claim = create_claim(
                            policy_id, "Flight delay",
                            f"Flight {flight_no.strip()} delayed by {delay_minutes} minutes; "
                            f"delay cover verified, CNY {amount:,.0f} paid automatically.",
                            date.today(), "", [], mode="Automatic claims flow",
                        )
                        claim["status"] = f"Approved — CNY {amount:,.0f} credited to account {ACCOUNT_SUFFIX}"
                        st.session_state.claims.insert(0, claim)
                        st.session_state.flight_payout = None
                        with st.container():
                            show_payout(amount, claim["claim_id"])
                else:  # Cancelled
                    cover = next((p for p in products
                                  if p.get("type") == "Flight Cancellation Insurance"), None)
                    if cover is None:
                        st.warning("This policy doesn't include flight cancellation coverage. "
                                   "The AI advisor can help you add it.")
                    else:
                        amount = float(cover.get("amount", 0) or 0)
                        claim = create_claim(
                            policy_id, "Flight cancellation",
                            f"Flight {flight_no.strip()} cancelled; "
                            f"cancellation cover verified, CNY {amount:,.0f} paid automatically.",
                            date.today(), "", [], mode="Automatic claims flow",
                        )
                        claim["status"] = f"Approved — CNY {amount:,.0f} credited to account {ACCOUNT_SUFFIX}"
                        st.session_state.claims.insert(0, claim)
                        with st.container():
                            show_payout(amount, claim["claim_id"])

    with tabs[1]:
        st.subheader("Sports injuries, illness and other incidents")
        st.caption("AI checks your document list for completeness before anything is submitted.")
        with st.form("assisted_claim_form"):
            policy_id = st.selectbox("Policy", list(policies), key="assist_policy")
            event_type = st.selectbox(
                "Incident type", ["Skiing / sports injury", "Sudden illness", "Traffic accident", "Other accident"],
                key="assist_event",
            )
            event_date = st.date_input("Date of incident", date.today(), key="assist_date")
            location = st.text_input("Location", key="assist_location", placeholder="e.g. Yabuli Ski Resort")
            description = st.text_area("What happened, and costs so far", key="assist_description",
                                        placeholder="e.g. Fell on the intermediate slope; clinic visit and X-ray, CNY 640.")
            diagnosis = st.file_uploader("Diagnosis certificate", type=["pdf", "png", "jpg", "jpeg"], key="diag")
            invoice = st.file_uploader("Medical invoices", type=["pdf", "png", "jpg", "jpeg"], key="invoice")
            medical = st.file_uploader("Medical records / reports", type=["pdf", "png", "jpg", "jpeg"], key="medical")
            accident = st.file_uploader("Incident report (if applicable)", type=["pdf", "png", "jpg", "jpeg"], key="accident")
            submit = st.form_submit_button("Check documents & submit claim", type="primary")

        if submit:
            required = [diagnosis, invoice, medical]
            missing = [name for name, file in zip(
                ["diagnosis certificate", "medical invoices", "medical records / reports"], required) if file is None]
            if event_type == "Traffic accident" and accident is None:
                missing.append("incident report")
            if not description.strip():
                missing.append("incident description")
            if missing:
                st.error("Still needed before we can submit: " + ", ".join(missing))
                st.info("Tip: the AI advisor can tell you exactly which documents your policy requires.")
            else:
                uploads = [f.name for f in [diagnosis, invoice, medical, accident] if f is not None]
                claim = create_claim(
                    policy_id, event_type, description.strip(), event_date,
                    location.strip(), uploads, mode="AI-assisted claims flow",
                )
                st.session_state.claims.insert(0, claim)
                st.success(f"Claim filed: {claim['claim_id']} — status: under review. "
                           "AI has checked your document list; we'll notify you as soon as the insurer responds.")

    with tabs[2]:
        render_claim_records()


def main():
    init_state()
    add_style()
    sidebar()
    page = st.session_state.page
    if page == "Home":
        render_home()
    elif page == "Create Trip Plan":
        render_assistant()
    elif page == "Portfolio":
        render_portfolio()
    elif page == "My Policies":
        render_policies()
    else:
        render_claims()

    st.divider()


if __name__ == "__main__":
    main()
