"""[A Module] LLM-enhanced advisor backend (optional layer).

Hybrid architecture (team decision, 2026-12-11):
    chat() in team_a_service.py first tries the LLM (this module); on ANY
    failure — no API key, network error, timeout, bad response — it falls
    back instantly to the rule-based advisor. The demo can never break
    because of the LLM.

Provider: Zhipu GLM (OpenAI-compatible endpoint), reached via plain
`requests` — no vendor SDK needed, nothing added to requirements.txt.

Configuration (environment variables, never hardcoded, never committed):
    ZHIPUAI_API_KEY   (or GLM_API_KEY / OPENAI_COMPATIBLE_API_KEY)
        Your key. Absent -> LLM silently disabled, rules answer everything.
    GLM_MODEL          default "glm-4.7"
    GLM_BASE_URL       default "https://open.bigmodel.cn/api/paas/v4"
    GLM_TIMEOUT_SEC     default 12 (demo safety: fail fast, degrade to rules)

Compliance guardrails are enforced in two layers:
    1. System prompt hardcodes the advisor persona + compliance rules
       (never promise payouts, defer to policy wording, no risk inflation).
    2. Grounding data: the live product catalog (B) and the current trip
       risk assessment are injected as read-only context, so the model
       speaks from the real data instead of improvising.
"""

import json
import os

import requests

DEFAULT_MODEL = "glm-4.7"
DEFAULT_BASE_URL = "https://open.bigmodel.cn/api/paas/v4"
DEFAULT_TIMEOUT_SEC = 12

_API_KEY_VARS = ("ZHIPUAI_API_KEY", "GLM_API_KEY", "OPENAI_COMPATIBLE_API_KEY")

_dotenv_loaded = False


def _load_dotenv():
    """Load .env next to this file if present (gitignored — presenter's machine only).

    Real environment variables take precedence, so an exported key always wins.
    BEACON_DISABLE_LLM=1 skips both the .env load and the LLM path entirely
    (used by tests to exercise the rule engine, and for offline demos).
    """
    global _dotenv_loaded
    if _dotenv_loaded:
        return
    _dotenv_loaded = True
    if os.environ.get("BEACON_DISABLE_LLM", "").strip() == "1":
        return
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, _, value = line.partition("=")
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key and key not in os.environ:
                    os.environ[key] = value
    except OSError:
        pass  # no .env -> fine, rules-only mode

SYSTEM_PROMPT = """You are the AI insurance advisor inside Beacon, an AI-powered travel insurance platform.

Your job: answer travelers' questions about travel insurance — coverage, policy wording, product comparison and claims. You may also chat naturally about their trip and give insurance-relevant suggestions.

Hard rules you must never break:
1. NEVER promise that a claim will be paid or an event will be covered. The insurance contract wording always prevails. When coverage depends on specific terms, say so explicitly.
2. NEVER exaggerate risks to push a sale. Recommendations must match the traveler's actual itinerary.
3. Only use the LIVE PRODUCT CATALOG and TRIP RISK CONTEXT provided below when citing products, prices or coverage. If a product or scenario is not in the data, say you don't have that information rather than inventing details.
4. Keep answers concise and traveler-friendly (usually under 200 words). Use short lists when comparing products.
5. Answer in the same language the traveler uses (English by default).

Product recommendation protocol (SUGGESTIONS marker):
When your answer recommends one or more insurance CATEGORIES (types) that exist in the LIVE PRODUCT CATALOG, end your reply with a single line in exactly this format:
SUGGESTIONS: [Type 1, Type 2]
Rules for the marker:
- Use the exact type names from the catalog (e.g. "SUGGESTIONS: [Ski Insurance, Travel Medical Insurance]").
- One marker line only, at the very end of the reply.
- If your answer does not recommend any specific category, end with: SUGGESTIONS: []
- The marker line is removed before display, so never refer to it in the prose."""


def _get_api_key():
    _load_dotenv()
    if os.environ.get("BEACON_DISABLE_LLM", "").strip() == "1":
        return None
    for var in _API_KEY_VARS:
        value = os.environ.get(var, "").strip()
        if value:
            return value
    # Cloud deployments (e.g. Streamlit Community Cloud): the key lives in the
    # platform's secrets store, not in environment variables.
    try:
        import streamlit as st
        value = st.secrets.get("ZHIPUAI_API_KEY", "")
        if value:
            return str(value)
    except Exception:
        pass
    return None


def llm_available():
    """True when an API key is present — used by tests and the UI status hint."""
    return _get_api_key() is not None


def _grounding_block(trip, assessment, catalog_products):
    """Build the read-only grounding context injected into the user turn.

    catalog_products: list of dicts from B's get_products() (already
    normalized by C's adapter or passed through directly).
    """
    parts = []
    if trip:
        parts.append(
            "TRIP RISK CONTEXT (from Beacon's rule-based risk engine — authoritative):\n"
            + json.dumps({"trip": trip, "assessment": assessment}, ensure_ascii=False, default=str)
        )
    if catalog_products:
        lines = []
        for p in catalog_products:
            lines.append(
                f"- {p.get('company')} | {p.get('name')} | type: {p.get('type')} | "
                f"price: CNY {p.get('price')} | medical: {p.get('medical_coverage', 0)} | "
                f"death/disability: {p.get('death_coverage', 0)} | "
                f"covered: {', '.join(p.get('coverage', []))} | "
                f"exclusions: {', '.join(p.get('exclusions', []))} | "
                f"deductible: {p.get('deductible')} | effective: {p.get('effective_time')}"
            )
        parts.append("LIVE PRODUCT CATALOG (the only products you may cite):\n" + "\n".join(lines))
    return "\n\n".join(parts)


def ask_llm(question, chat_history, trip=None, assessment=None, catalog_products=None):
    """Ask the LLM one question with grounded context.

    Returns the reply string, or None on any failure (caller falls back
    to the rule-based advisor — never raises).
    """
    api_key = _get_api_key()
    if not api_key:
        return None

    base_url = os.environ.get("GLM_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    model = os.environ.get("GLM_MODEL", DEFAULT_MODEL)
    timeout = float(os.environ.get("GLM_TIMEOUT_SEC", DEFAULT_TIMEOUT_SEC))

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    # Replay recent history for continuity (cap at 6 turns to control cost/latency)
    for role, content in chat_history[-6:]:
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content})

    grounding = _grounding_block(trip, assessment, catalog_products)
    user_block = question
    if grounding:
        user_block = f"{question}\n\n---\n[Context provided by the platform — read-only, do not repeat it verbatim]\n{grounding}"
    messages.append({"role": "user", "content": user_block})

    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}",
                     "Content-Type": "application/json"},
            json={"model": model, "messages": messages,
                  "temperature": 0.3, "max_tokens": 800},
            timeout=timeout,
        )
        response.raise_for_status()
        data = response.json()
        reply = (data.get("choices") or [{}])[0].get("message", {}).get("content", "")
        reply = (reply or "").strip()
        return reply or None
    except Exception:
        # Any failure -> None -> caller degrades to rules. Never raise.
        return None


def parse_suggestions(reply, valid_types):
    """Split the SUGGESTIONS marker off an LLM reply.

    Returns (clean_reply, [suggested types]) — suggested types are filtered
    against valid_types (the catalog vocabulary) so a hallucinated type name
    can never reach the UI. Missing/malformed marker -> ([], clean reply).
    """
    if not reply:
        return reply, []
    valid = {t.lower(): t for t in (valid_types or [])}

    def _extract(message):
        lines = message.rstrip().splitlines()
        if not lines:
            return message, []
        last = lines[-1].strip()
        if not last.upper().startswith("SUGGESTIONS:"):
            return message, []
        raw = last.split(":", 1)[1].strip().strip("[]").strip()
        found = []
        for name in raw.split(","):
            name = name.strip()
            if not name:
                continue
            # Exact vocabulary match only — protects against hallucinated types
            if name.lower() in valid:
                found.append(valid[name.lower()])
        return "\n".join(lines[:-1]).rstrip(), found

    clean, found = _extract(reply)
    if found:
        return clean, found
    # Marker not on its own line (model merged it) — try inline extraction
    if "SUGGESTIONS:" in reply:
        head, _, tail = reply.rpartition("SUGGESTIONS:")
        raw = tail.strip().strip("[]").strip()
        found = [valid[n.strip().lower()] for n in raw.split(",")
                 if n.strip() and n.strip().lower() in valid]
        return head.rstrip(), found
    return reply, []
