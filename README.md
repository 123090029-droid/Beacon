# Beacon · AI-Powered Travel Insurance Platform

**Explore Freely. Stay Protected.**

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://beacon-g6fhuvnwzhrhzrkdnpmpdo.streamlit.app)

Beacon plans your insurance around your trip — not the other way around. Tell it where you're going and what you'll be doing: AI maps the risks along your route, recommends the coverage that actually matters, lets you compare and freely combine products from multiple insurers in one portfolio, and settles verified claims automatically.

- 🧭 **Smart Planning** — AI reads your itinerary and turns it into a risk map and coverage checklist
- 🛡️ **Smart Matching** — one catalog across insurers, with prices, sums insured and exclusions side by side
- 🧩 **Flexible Portfolio** — pick, swap and tier products yourself; the total updates live against your budget
- 🧾 **Smart Claims** — flight disruptions are verified and paid automatically; everything else gets an AI-guided checklist
- 🔔 **Proactive Protection** — after the trip, Beacon reminds you about benefits you might have forgotten

---

## Quick Start

**Option A — try it online (no setup).** Beacon is hosted on Streamlit Community Cloud:

> **https://beacon-g6fhuvnwzhrhzrkdnpmpdo.streamlit.app**

The hosted build ships with a working Zhipu GLM key, so the advisor runs in 🧠 **LLM mode** out of the box. The key is held in the platform's encrypted secrets store — it is never part of this repository. (Community Cloud may ask first-time visitors to sign in with a free account; apps also sleep after 12 hours of inactivity and wake on the first visit.)

**Option B — run it locally.** Requires Python 3.10+.

```bash
cd travel_insurance_C_final
pip install -r requirements.txt
streamlit run app.py
```

Open the printed Local URL (usually `http://localhost:8501`). Everything runs locally — no database, no external services required.

### LLM advisor: the hosted GLM key, or bring your own

The built-in advisor already answers coverage, wording, comparison and claims questions out of the box (rule engine). The hosted app above is configured for Zhipu GLM; running locally, add your own GLM key:

```bash
cp .env.example .env   # then paste your key into ZHIPUAI_API_KEY= (free key: open.bigmodel.cn)
```

The chat panel shows 🧠 **LLM mode** when the key works. Without a key — or if the network drops — the advisor automatically falls back to 🧭 **Rule mode**, so the product never breaks offline.

**Using other LLMs (OpenAI, DeepSeek, Kimi, Qwen, Claude, …)?** Download the repo and run locally with your own API key. The advisor speaks the OpenAI-compatible `chat/completions` protocol, so most providers drop in via environment variables only:

| Provider | `GLM_BASE_URL` | `GLM_MODEL` | Key variable |
|---|---|---|---|
| Zhipu GLM (default) | `https://open.bigmodel.cn/api/paas/v4` | `glm-4.7` | `ZHIPUAI_API_KEY` |
| OpenAI | `https://api.openai.com/v1` | `gpt-4o` etc. | `OPENAI_COMPATIBLE_API_KEY` |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` | `OPENAI_COMPATIBLE_API_KEY` |
| Kimi (Moonshot) | `https://api.moonshot.cn/v1` | `kimi-*` | `OPENAI_COMPATIBLE_API_KEY` |

Claude's native Anthropic API is **not** OpenAI-compatible, so using Claude requires a small change to `llm_advisor.py` (endpoint and auth headers). The hosted build is configured for GLM only — local deployment is the recommended path for any other provider.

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
```

## Running the tests

```bash
cd travel_insurance_C_final
python -m unittest tests.test_team_a_service tests.test_adapters tests.test_app_smoke
```

27 tests cover the risk rules, advisor fallbacks (the LLM can never break the demo), catalog matching, checkout and page rendering.

## Notes

Products, policies and payouts in Beacon are demonstration data. Claim amounts, coverage tiers and account references are part of the product experience; they do not constitute real insurance offers.

---

# Beacon · AI 驱动的智能旅行保险平台（中文版）

**Explore Freely. Stay Protected. · 畅意探索，安心随行。**

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://beacon-g6fhuvnwzhrhzrkdnpmpdo.streamlit.app)

Beacon 让保险围绕你的旅程规划，而不是让你为旅程去研究保险。只需告诉它你要去哪、要做什么：AI 自动分析沿途风险、推荐真正需要的保障，整合多家保险公司的产品供你自由组合，并对可验证的理赔自动完成赔付。

- 🧭 **Smart Planning 智能规划** —— AI 读懂你的行程，把它变成一张风险地图和保障清单
- 🛡️ **Smart Matching 智能匹配** —— 一个目录看遍各家保险公司，价格、保额、免责条款并排对比
- 🧩 **Flexible Portfolio 自由组合** —— 自己挑选、替换、调整产品档位，总价随预算实时更新
- 🧾 **Smart Claims 智能理赔** —— 航班延误/取消自动核赔支付，其他事故有 AI 材料清单引导
- 🔔 **Proactive Protection 主动保障** —— 旅程结束后，Beacon 主动提醒你可能遗忘的理赔权益

---

## 快速开始

**方式 A —— 在线体验（零安装）。** Beacon 部署在 Streamlit Community Cloud：

> **https://beacon-g6fhuvnwzhrhzrkdnpmpdo.streamlit.app**

线上版本已配置可用的智谱 GLM Key，顾问开箱即以 🧠 **LLM mode** 运行。Key 保存在平台的加密 Secrets 中，**不会出现在本仓库里**。（Community Cloud 可能要求访客注册一个免费账号；应用闲置 12 小时会休眠，首次访问点击即可唤醒。）

**方式 B —— 本地运行。** 需要 Python 3.10 及以上版本。

```bash
cd travel_insurance_C_final
pip install -r requirements.txt
streamlit run app.py
```

打开终端显示的 Local URL（通常是 `http://localhost:8501`）。全部功能本地运行，无需数据库、无需外部服务。

### LLM 顾问：线上 GLM Key，或自带 Key

内置顾问开箱即答——保险保障、条款解读、产品对比、理赔咨询（规则引擎驱动）。上面的线上版本已配好 GLM；本地运行请配置自己的 GLM Key：

```bash
cp .env.example .env   # 然后把你的 key 填进 ZHIPUAI_API_KEY=（免费 key：open.bigmodel.cn）
```

Key 生效时聊天面板显示 🧠 **LLM mode**。没有 key、或演示中途断网，顾问会自动降级为 🧭 **Rule mode**——产品永远在线可用。

**想用 ChatGPT、Claude、DeepSeek、Kimi、Qwen 等其他 LLM？** 请下载仓库到本地运行，并替换成你自己的 API Key。顾问走的是 OpenAI 兼容的 `chat/completions` 协议，大多数服务商只需改环境变量即可接入：

| 服务商 | `GLM_BASE_URL` | `GLM_MODEL` | Key 环境变量 |
|---|---|---|---|
| 智谱 GLM（默认） | `https://open.bigmodel.cn/api/paas/v4` | `glm-4.7` | `ZHIPUAI_API_KEY` |
| OpenAI（ChatGPT） | `https://api.openai.com/v1` | `gpt-4o` 等 | `OPENAI_COMPATIBLE_API_KEY` |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` | `OPENAI_COMPATIBLE_API_KEY` |
| Kimi（月之暗面） | `https://api.moonshot.cn/v1` | `kimi-*` | `OPENAI_COMPATIBLE_API_KEY` |

Claude 的 Anthropic 原生 API **不兼容** OpenAI 协议，如需使用 Claude 需小幅修改 `llm_advisor.py`（端点与鉴权头）。线上托管版仅配置了 GLM——使用其他服务商建议一律走本地部署。

## 五大页面

| 页面 | 在这里做什么 |
|---|---|
| **Home 首页** | 产品概览、当前行程一览，以及"旅程结束检查理赔机会"的主动提醒入口 |
| **Create Trip Plan 创建行程** | 左栏填写出发地、目的地、日期、交通方式和活动；右栏与 AI 顾问对话。提交即运行 AI 风险分析 |
| **Portfolio 保险组合** | 对比各公司产品、选择保障档位、组建你的组合并结算——AI 顾问依然在侧 |
| **My Policies 我的保单** | 所有保单集中管理：保单号、保费、保障期间、一键理赔 |
| **Claims Center 理赔中心** | 航班延误/取消自动赔付；其他事故由 AI 材料完整性清单引导提交 |

### 试一试演示场景

1. 打开 **Create Trip Plan**——表单已预填旗舰场景：*深圳 → 哈尔滨，5 天，飞机往返，滑雪，预算 ¥100*。点击 **Analyze my trip →**。风险引擎会输出 7 个风险场景（航班、全程、雪场），每个都有等级、理由和建议的保险类型。
2. 在右侧聊天框问：*"If I get hurt skiing, does general accident insurance pay?"*——或任何问题。当顾问推荐保障时，会出现 **＋ Add …** 快捷按钮；在此页点击会直接跳到对应产品。
3. 打开 **Portfolio**。AI 建议的类型带 🗼 标记。逐类对比三家公司，调整保障档位，留意总价与预算的对比。问顾问 *"which ski insurance is best?"* 会得到实时对比——然后点 **＋ Add Ski Insurance**，看着它当场落入你的组合。
4. 勾选 **"I have read the relevant terms and agree to the insurance portfolio above."**，点击 **Confirm portfolio & purchase**。保单随即出现在 **My Policies**。
5. 打开 **Claims → Flight disruption (automatic)**。输入航班 *ZH9615*、状态 *Delayed*、时长 185 分钟。Beacon 核验保单是否承保、是否达到 2 小时赔付阈值——然后渲染入账卡：*Claim approved. CNY 300 has been credited to your account ending in ••4821.*
6. 回到 **Home**，点击 **Check my trip for claim opportunities**，体验旅程结束后的主动理赔提醒。

## AI 是怎么工作的

双引擎，一个顾问：

- **风险引擎（确定性规则）**。21 条结构化规则把交通方式和旅行活动映射为风险场景与保险类型，每条都附普通人能读懂的理由和风险等级。推荐结果天然可解释——没有黑箱，也绝不夸大风险：城市观光永远不会触发运动专项险，高铁出行会明确告诉你不需要航班险。
- **LLM 顾问（自由对话）**。配置 key 后，旅行者的问题由 GLM 回答，回答时注入实时产品目录与当前风险评估作为接地数据——它引用的是真实产品、真实价格、真实免责条款，永不承诺赔付，一切以保险合同条款为准。它建议的保险类型必须先通过产品目录词汇校验，才能出现在界面上。

## 理赔，本该如此

- **自动理赔**：航班延误/取消按保单条款当场核赔（是否承保 + 延误阈值 + 赔付档位）。通过的理赔立即渲染入账到账户的赔付卡。
- **辅助理赔**：受伤、就医类事故，理赔中心引导五步操作，提交前先检查材料清单完整性，并持续同步理赔状态。

## 仓库结构

```
travel_insurance_C_final/        # 产品本体
├── app.py                       # 五页面应用
├── team_a_service.py            # 风险引擎 + 规则版顾问
├── team_b_service.py            # 产品目录 + 结算
├── llm_advisor.py               # 可选 LLM 层（GLM），规则兜底
├── services/adapters.py        # 模块集成 + 字段归一化
├── services/claims.py          # 理赔记录
└── tests/                       # 单元测试 + 页面冒烟测试
```

## 运行测试

```bash
cd travel_insurance_C_final
python -m unittest tests.test_team_a_service tests.test_adapters tests.test_app_smoke
```

27 项测试覆盖风险规则、顾问降级（LLM 永远不会弄坏演示）、目录匹配、结算与页面渲染。

## 说明

Beacon 中的产品、保单与赔付均为演示数据。赔付金额、保障档位与账户信息属于产品体验的一部分，不构成真实的保险要约。
