# Beacon · AI-Powered Travel Insurance Platform

**Explore Freely. Stay Protected.**

Beacon plans your insurance around your trip — not the other way around. Tell it where you're going and what you'll be doing: AI maps the risks along your route, recommends the coverage that actually matters, lets you compare and freely combine products from multiple insurers in one portfolio, and settles verified claims automatically.

- 🧭 **Smart Planning** — AI reads your itinerary and turns it into a risk map and coverage checklist
- 🛡️ **Smart Matching** — one catalog across insurers, with prices, sums insured and exclusions side by side
- 🧩 **Flexible Portfolio** — pick, swap and tier products yourself; the total updates live against your budget
- 🧾 **Smart Claims** — flight disruptions are verified and paid automatically; everything else gets an AI-guided checklist
- 🔔 **Proactive Protection** — after the trip, Beacon reminds you about benefits you might have forgotten

---

## Quick Start

Requires Python 3.10+.

```bash
cd travel_insurance_C_final
pip install -r requirements.txt
streamlit run app.py
```

Open the printed Local URL (usually `http://localhost:8501`). Everything runs locally — no database, no external services required.

### Optional: enable the LLM advisor

The built-in advisor already answers coverage, wording, comparison and claims questions out of the box (rule engine). To make it fully conversational, add a Zhipu GLM API key:

```bash
cp .env.example .env   # then paste your key into ZHIPUAI_API_KEY=
```

The chat panel shows 🧠 **LLM mode** when the key works. Without a key — or if the network drops mid-demo — the advisor automatically falls back to 🧭 **Rule mode**, so the product never breaks offline.

## A Five-Page Product

| Page | What happens there |
|---|---|
| **Home** | Product overview, your trip at a glance, and the post-trip "check for claim opportunities" reminder |
| **Create Trip Plan** | Fill in origin, destination, dates, transport and activities — left pane. Chat with your advisor — right pane. Submitting runs the AI risk analysis |
| **Portfolio** | Compare insurers, pick coverage tiers, build your portfolio and check out — with the advisor still at your side |
| **My Policies** | Every policy in one place: numbers, premium, coverage period, one-tap claims |
| **Claims Center** | Automatic payouts for flight delay/cancellation; AI-assisted claims with a document-completeness checklist |

### Try the demo scenario

1. Open **Create Trip Plan** — the form is pre-filled with the flagship scenario: *Shenzhen → Harbin, 5 days, by air, skiing, budget CNY 100*. Click **Analyze my trip →**. The risk engine returns 7 risk scenarios across the flight, the journey and the slopes, each with a level, a reason and a suggested coverage type.
2. In the chat pane, ask: *"If I get hurt skiing, does general accident insurance pay?"* — or anything else. When the advisor recommends coverage, **＋ Add …** buttons appear; on this page they take you straight to the matching products.
3. Open **Portfolio**. The AI-suggested categories are starred. Compare the three insurers per category, tune the coverage tier, and watch the total against your budget. Ask the advisor *"which ski insurance is best?"* for a live comparison — then click **＋ Add Ski Insurance** and watch it land in your portfolio immediately.
4. Tick **"I have read the relevant terms and agree to the insurance portfolio above."** and click **Confirm portfolio & purchase**. Your policy appears under **My Policies**.
5. Open **Claims → Flight disruption (automatic)**. Enter flight *ZH9615*, status *Delayed*, 185 minutes. Beacon verifies the policy covers it, checks the 2-hour threshold — and renders the payout: *Claim approved. CNY 300 has been credited to your account ending in ••4821.*
6. Back on **Home**, click **Check my trip for claim opportunities** to see the proactive post-trip reminder.

## How the AI works

Two engines, one advisor:

- **Risk engine (deterministic).** 21 structured rules map transport modes and activities to risk scenarios and coverage types, each with a plain-language reason and a risk level. Recommendations are explainable by design — no black box, no risk inflation: city sightseeing never triggers specialty sports cover, and rail trips are told they don't need flight products.
- **LLM advisor (conversational).** When a key is present, the traveler's question is answered by GLM with the live product catalog and the current risk assessment injected as grounding — it cites real products, real prices and real exclusions, never promises payouts, and always defers to the policy wording. Suggested coverage it proposes is validated against the catalog vocabulary before it can appear in the UI.

## Claims, as they should be

- **Automatic:** flight delay/cancellation claims are adjudicated on the spot against the policy terms (coverage presence + delay threshold + payout tier). Approved claims render a credited-to-account payout card immediately.
- **Assisted:** for injuries and medical care, the claim center walks through five steps, checks the document list for completeness before anything is submitted, and keeps you posted on the claim's status.

## Repository layout

```
travel_insurance_C_final/        # the product
├── app.py                       # five-page application
├── team_a_service.py            # risk engine + rule-based advisor
├── team_b_service.py            # product catalog + checkout
├── llm_advisor.py               # optional LLM layer (GLM), rule fallback
├── services/adapters.py        # module integration + field normalization
├── services/claims.py          # claim records
└── tests/                       # unit tests + page smoke test
docs/                            # product overview (PDF)
src/                             # earlier React prototype, kept for reference
```

## Running the tests

```bash
cd travel_insurance_C_final
python -m unittest tests.test_team_a_service tests.test_adapters tests.test_app_smoke
```

27 tests cover the risk rules, advisor fallbacks (the LLM can never break the demo), catalog matching, checkout and page rendering.

## Notes

Products, policies and payouts in Beacon are demonstration data. Claim amounts, coverage tiers and account references are part of the product experience; they do not constitute real insurance offers.
