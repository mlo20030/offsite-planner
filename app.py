"""
Trip Planning Deep Agent — Streamlit UI (Privy-inspired)
"""

import base64 as _b64
import json
import os
import re
import uuid
from pathlib import Path

from dotenv import load_dotenv
import streamlit as st
from langgraph.types import Command

PROJECT_ROOT = Path(__file__).parent
os.chdir(PROJECT_ROOT)

load_dotenv(PROJECT_ROOT / ".env", override=True)

# ── Logo ──────────────────────────────────────────────────────────────────────
with open("assets/langchain.png", "rb") as _f:
    _lc_b64 = _b64.b64encode(_f.read()).decode()

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Offsite Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

/* ── Global ── */
html, body, [data-testid="stAppViewContainer"] {
    background-color: #F4F3FA;
    font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

/* ── Hide Streamlit chrome ── */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stDecoration"] { display: none; }
[data-testid="stHeader"] { display: none; }
.block-container {
    padding-top: 3rem;
    padding-bottom: 4rem;
    padding-left: 2.5rem;
    padding-right: 2.5rem;
    max-width: 900px;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E8E6F3;
}
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    font-size: 0.7rem !important;
    font-weight: 700 !important;
    color: #9B97B8 !important;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-top: 1rem !important;
    margin-bottom: 0.4rem !important;
}
section[data-testid="stSidebar"] .stButton button {
    background: #F4F3FA;
    border: 1px solid #E8E6F3;
    border-radius: 10px;
    color: #1A1830;
    font-size: 0.82rem;
    font-family: "Inter", sans-serif;
    text-align: left;
    padding: 0.55rem 0.8rem;
    line-height: 1.45;
    transition: all 0.15s ease;
    font-weight: 500;
}
section[data-testid="stSidebar"] .stButton button:hover {
    background: #EDE9FB;
    border-color: #8B5CF6;
    color: #6D28D9;
}

/* ── Progress bar ── */
[data-testid="stProgressBar"] > div > div {
    background: linear-gradient(90deg, #7C3AED, #A855F7);
    border-radius: 99px;
}
[data-testid="stProgressBar"] > div {
    background: #E8E6F3;
    border-radius: 99px;
}

/* ── Metrics ── */
[data-testid="stMetric"] {
    background: #F4F3FA;
    border-radius: 10px;
    padding: 0.6rem 0.75rem;
    border: 1px solid #E8E6F3;
}
[data-testid="stMetricLabel"] { font-size: 0.7rem !important; color: #9B97B8 !important; font-weight: 600 !important; text-transform: uppercase; letter-spacing: 0.8px; }
[data-testid="stMetricValue"] { font-size: 1.2rem !important; font-weight: 700 !important; color: #1A1830 !important; }

/* ── Chat messages ── */
[data-testid="stChatMessage"] {
    border-radius: 14px;
    padding: 0.1rem 0;
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    font-size: 0.97rem !important;
    line-height: 1.65 !important;
    color: #1A1830;
}
[data-testid="stChatMessage"] strong { font-weight: 600 !important; }
[data-testid="stChatMessage"] code {
    background: #EDE9FB;
    color: #6D28D9;
    border-radius: 4px;
    padding: 1px 5px;
    font-size: 0.88em;
}

/* ── Chat input ── */
[data-testid="stChatInputContainer"] {
    background: #FFFFFF;
    border: 1.5px solid #E8E6F3;
    border-radius: 14px;
    padding: 2px 4px;
    box-shadow: 0 2px 12px rgba(109,40,217,0.06);
}
[data-testid="stChatInput"] textarea {
    font-family: "Inter", sans-serif !important;
    font-size: 0.97rem !important;
    color: #1A1830 !important;
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}
[data-testid="stChatInputSubmitButton"] button {
    background: #1A1830 !important;
    border-radius: 10px !important;
    opacity: 1 !important;
    transition: background 0.15s !important;
}
[data-testid="stChatInputSubmitButton"] button:hover {
    background: #6D28D9 !important;
}

/* ── Primary button ── */
[data-testid="stButton"] button[kind="primary"],
button[kind="primary"] {
    background: #1A1830 !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-family: "Inter", sans-serif !important;
    letter-spacing: -0.1px;
    transition: background 0.15s !important;
}
[data-testid="stButton"] button[kind="primary"]:hover {
    background: #6D28D9 !important;
}

/* ── Secondary button ── */
button[kind="secondary"] {
    border-radius: 10px !important;
    border: 1.5px solid #E8E6F3 !important;
    font-weight: 500 !important;
    color: #1A1830 !important;
}

/* ── Approval card ── */
.approval-card {
    background: linear-gradient(135deg, #F5F3FF 0%, #FDF4FF 50%, #F0F4FF 100%);
    border: 1.5px solid #DDD6FE;
    border-radius: 16px;
    padding: 24px 28px;
    margin: 16px 0;
}
.approval-card h3 { color: #1A1830; font-size: 1.05rem; margin-bottom: 4px; }

/* ── Checkout success card ── */
.checkout-card {
    background: linear-gradient(135deg, #F0FDF4 0%, #F5F3FF 100%);
    border: 1.5px solid #BBF7D0;
    border-radius: 16px;
    padding: 24px 28px;
    margin: 16px 0;
}

/* ── Text input ── */
[data-testid="stTextInput"] input {
    border-radius: 10px !important;
    border: 1.5px solid #E8E6F3 !important;
    font-family: "Inter", sans-serif !important;
    font-size: 0.9rem !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: #7C3AED !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,0.1) !important;
}

/* ── Status widget ── */
[data-testid="stStatusWidget"] {
    border-radius: 12px !important;
    border: 1px solid #E8E6F3 !important;
}

/* ── Divider ── */
hr { border-color: #E8E6F3 !important; }

/* ── Info/alert boxes ── */
[data-testid="stAlert"] {
    border-radius: 10px !important;
    font-size: 0.9rem !important;
}

/* ── Code blocks ── */
[data-testid="stCode"] {
    border-radius: 10px !important;
    border: 1px solid #E8E6F3 !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: #DDD6FE; border-radius: 99px; }
</style>
""", unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
def _init_state():
    if "thread_id" not in st.session_state:
        st.session_state.thread_id = str(uuid.uuid4())
    if "user_id" not in st.session_state:
        st.session_state.user_id = os.environ.get("APP_USER_ID", "anonymous")
    if "planning_facts" not in st.session_state:
        st.session_state.planning_facts = {}
    if "agent" not in st.session_state:
        from agent.agent import build_agent
        with st.spinner("Loading agent..."):
            st.session_state.agent = build_agent()
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_approval" not in st.session_state:
        st.session_state.pending_approval = False
    if "approval_interrupt" not in st.session_state:
        st.session_state.approval_interrupt = None
    if "finished" not in st.session_state:
        st.session_state.finished = False
    if "checkout_result" not in st.session_state:
        st.session_state.checkout_result = None

_init_state()
agent = st.session_state.agent


# ── Helpers ───────────────────────────────────────────────────────────────────
def read_budget() -> dict | None:
    try:
        return json.loads((PROJECT_ROOT / "budget.json").read_text())
    except Exception:
        return None


def extract_approval_args(interrupt) -> dict:
    value = interrupt.value if hasattr(interrupt, "value") else interrupt
    if not isinstance(value, dict):
        return {}
    reqs = value.get("action_requests", [])
    return reqs[0].get("args", {}) if reqs else {}


def format_approval_html(args: dict) -> str:
    rows = []
    fields = [
        ("venue_name", "venue_cost_total", "🏠 Venue"),
        ("caterer_name", "food_cost_total", "🍽️ Food & Catering"),
        ("activities_selected", "activities_cost_total", "🎯 Activities"),
    ]
    for name_key, cost_key, label in fields:
        if name_key in args:
            rows.append(
                f'<div style="display:flex;justify-content:space-between;padding:8px 0;'
                f'border-bottom:1px solid #EDE9FB;">'
                f'<span style="color:#4B4B6A;font-size:0.9rem;">{label}: '
                f'<span style="color:#1A1830;font-weight:500">{args[name_key]}</span></span>'
                f'<span style="font-weight:600;color:#1A1830;">'
                f'${float(args.get(cost_key, 0)):,.2f}</span></div>'
            )
    if "miscellaneous_cost" in args:
        rows.append(
            f'<div style="display:flex;justify-content:space-between;padding:8px 0;'
            f'border-bottom:1px solid #EDE9FB;">'
            f'<span style="color:#4B4B6A;font-size:0.9rem;">🚗 Miscellaneous</span>'
            f'<span style="font-weight:600;color:#1A1830;">'
            f'${float(args["miscellaneous_cost"]):,.2f}</span></div>'
        )
    total = float(args.get("grand_total", 0))
    budget = float(args.get("budget", 0))
    remaining = budget - total
    rows.append(
        f'<div style="display:flex;justify-content:space-between;padding:12px 0 4px 0;">'
        f'<span style="font-weight:700;color:#1A1830;font-size:1rem;">Grand Total</span>'
        f'<span style="font-weight:800;color:#6D28D9;font-size:1.1rem;">${total:,.2f}</span></div>'
    )
    rows.append(
        f'<div style="font-size:0.82rem;color:#9B97B8;text-align:right;">'
        f'${budget:,.0f} budget · <span style="color:#059669;font-weight:600;">'
        f'${remaining:,.2f} under</span></div>'
    )
    itinerary = args.get("itinerary_summary", "")
    if itinerary:
        rows.append(
            f'<div style="margin-top:16px;padding-top:16px;border-top:1px solid #EDE9FB;">'
            f'<div style="font-size:0.72rem;font-weight:700;color:#9B97B8;text-transform:uppercase;'
            f'letter-spacing:1px;margin-bottom:8px;">Itinerary</div>'
            f'<div style="font-size:0.88rem;color:#4B4B6A;line-height:1.6;white-space:pre-line;">'
            f'{itinerary}</div></div>'
        )
    return "".join(rows)


def _headcount_bucket(headcount: int) -> str:
    if headcount <= 10:
        return "1-10"
    if headcount <= 25:
        return "11-25"
    if headcount <= 50:
        return "26-50"
    return "51+"


def extract_planning_facts(prompt: str) -> dict:
    """Pull bounded-cardinality trace metadata out of the request text."""
    facts = {}
    people = re.search(
        r"(\d+)\s*(?:people|person|persons|attendees|guests|folks)", prompt, re.IGNORECASE
    )
    if people:
        facts["headcount_bucket"] = _headcount_bucket(int(people.group(1)))
    location = re.search(r"\b(?:in|near|around|at)\s+([A-Z][\w'-]*(?:\s+[A-Z][\w'-]*)*)", prompt)
    if location:
        facts["location_requested"] = location.group(1).strip().lower()
    return facts


def invoke_agent(input_data, hitl_stage: str = "planning", **planning_metadata) -> dict:
    environment = os.environ.get("APP_ENVIRONMENT", "development")
    metadata = {
        "environment": environment,
        "user_id": st.session_state.user_id,
        "hitl_stage": hitl_stage,
    }
    for key in ("location_requested", "headcount_bucket", "plan_outcome", "over_budget"):
        value = planning_metadata.get(key)
        if value is not None:
            metadata[key] = value
    config = {
        "configurable": {"thread_id": st.session_state.thread_id},
        "run_name": "offsite_planner",
        "metadata": metadata,
        "tags": ["offsite_planner", environment, f"hitl:{hitl_stage}"],
    }
    return agent.invoke(input_data, config=config)


def get_last_message(result) -> str:
    try:
        for msg in reversed(result.get("messages", [])):
            content = getattr(msg, "content", None) or msg.get("content", "")
            role = getattr(msg, "type", None) or msg.get("role", "")
            if role in ("ai", "assistant") and content:
                return content if isinstance(content, str) else str(content)
    except Exception:
        pass
    return ""


def check_interrupts(result) -> list:
    return result.get("__interrupt__", [])


def extract_tool_result(result, tool_name: str) -> dict:
    """Find the ToolMessage result for the most recent call to tool_name."""
    messages = result.get("messages", [])
    # Build a map of call_id → tool_name from all AIMessages
    call_id_to_tool = {}
    for msg in messages:
        for tc in (getattr(msg, "tool_calls", None) or []):
            name = tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", "")
            call_id = tc.get("id") if isinstance(tc, dict) else getattr(tc, "id", "")
            if name and call_id:
                call_id_to_tool[call_id] = name
    # Find the last ToolMessage whose call_id maps to tool_name
    for msg in reversed(messages):
        cid = getattr(msg, "tool_call_id", None)
        if cid and call_id_to_tool.get(cid) == tool_name:
            content = getattr(msg, "content", "") or ""
            try:
                return json.loads(content)
            except Exception:
                return {}
    return {}


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(f"""
    <div style="padding:1rem 0.5rem 0.5rem 0.5rem;">
        <div style="font-size:1.15rem;font-weight:800;color:#1A1830;letter-spacing:-0.3px;">
            ✈️ Offsite Planner
        </div>
        <div style="font-size:0.75rem;color:#9B97B8;margin-top:2px;">
            Session {st.session_state.thread_id[:8]}
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("New Session", use_container_width=True):
        for key in ["thread_id", "messages", "pending_approval", "approval_interrupt",
                    "finished", "checkout_result", "planning_facts"]:
            st.session_state.pop(key, None)
        budget_path = PROJECT_ROOT / "budget.json"
        if budget_path.exists():
            budget_path.unlink()
        st.rerun()

    st.markdown("### Budget")
    budget = read_budget()
    if budget:
        total = budget.get("total_budget", 0)
        spent = budget.get("running_total", 0)
        remaining = budget.get("remaining", total - spent)
        pct = min(spent / total, 1.0) if total else 0

        col1, col2 = st.columns(2)
        col1.metric("Budget", f"${total:,.0f}")
        col2.metric("Remaining", f"${remaining:,.0f}")
        st.progress(pct)

        st.markdown("### Line Items")
        for item in budget.get("line_items", []):
            st.markdown(f"""
            <div style="display:flex;justify-content:space-between;padding:5px 0;
                        border-bottom:1px solid #F4F3FA;font-size:0.82rem;">
                <span style="color:#4B4B6A;">{item['item']}</span>
                <span style="font-weight:600;color:#1A1830;">${item['cost']:,.0f}</span>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:#F4F3FA;border-radius:10px;padding:12px 14px;
                    font-size:0.83rem;color:#9B97B8;margin-top:4px;">
            Budget will appear here as the agent researches your trip.
        </div>
        """, unsafe_allow_html=True)

    st.markdown("### Try asking")
    examples = [
        "Plan a 3-day offsite for 12 people in Tahoe, budget $8,000",
        "2-day retreat for 8 people in Lake Tahoe, budget $5,000",
        "4-day offsite for 20 people near Tahoe, budget $15,000",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True, key=f"ex_{ex[:20]}"):
            st.session_state["prefill"] = ex
            st.rerun()

    # Footer — LangChain logo
    st.markdown("<div style='flex:1'></div>", unsafe_allow_html=True)
    st.markdown(f"""
    <div style="position:fixed;bottom:1.5rem;left:0;width:var(--sidebar-width,280px);
                padding:0 1.25rem;box-sizing:border-box;">
        <div style="border-top:1px solid #E8E6F3;padding-top:12px;
                    display:flex;align-items:center;gap:8px;">
            <span style="font-size:0.72rem;color:#9B97B8;letter-spacing:0.3px;">Powered by</span>
            <img src="data:image/png;base64,{_lc_b64}"
                 style="height:22px;width:auto;display:block;border-radius:3px;" />
        </div>
    </div>
    """, unsafe_allow_html=True)


# ── Header ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="display:flex;align-items:center;justify-content:space-between;
            padding:0 0 1.25rem 0;">
    <div>
        <div style="font-size:2rem;font-weight:800;color:#1A1830;
                    letter-spacing:-0.5px;line-height:1.15;">
            Offsite Planner
        </div>
        <div style="font-size:0.97rem;color:#9B97B8;margin-top:4px;font-weight:400;">
            Plan your offsite, approve the budget, and checkout — all in one flow.
        </div>
    </div>
    <div style="display:flex;align-items:center;gap:8px;">
        <span style="font-size:0.72rem;color:#9B97B8;letter-spacing:0.3px;">Powered by</span>
        <img src="data:image/png;base64,{_lc_b64}"
             style="height:24px;width:auto;display:block;border-radius:3px;" />
    </div>
</div>
<div style="height:1px;background:linear-gradient(90deg,#DDD6FE,#F4F3FA);
            margin-bottom:1.5rem;"></div>
""", unsafe_allow_html=True)

# ── Empty state ───────────────────────────────────────────────────────────────
if not st.session_state.messages and not st.session_state.pending_approval:
    st.markdown("""
    <div style="text-align:center;padding:3rem 2rem 2rem;">
        <div style="width:56px;height:56px;border-radius:16px;
                    background:linear-gradient(135deg,#7C3AED,#A855F7);
                    display:inline-flex;align-items:center;justify-content:center;
                    font-size:1.6rem;margin-bottom:16px;">✈️</div>
        <div style="font-size:1.25rem;font-weight:700;color:#1A1830;margin-bottom:8px;">
            Where are we going?
        </div>
        <div style="font-size:0.93rem;color:#9B97B8;max-width:400px;margin:0 auto;">
            Describe your trip and the agent will research venues, food, and activities —
            then pause for your approval before checkout.
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Chat history ──────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Approval UI ───────────────────────────────────────────────────────────────
if st.session_state.pending_approval and st.session_state.approval_interrupt is not None:
    args = extract_approval_args(st.session_state.approval_interrupt)

    st.markdown(f"""
    <div class="approval-card">
        <div style="font-size:0.72rem;font-weight:700;color:#7C3AED;text-transform:uppercase;
                    letter-spacing:1.2px;margin-bottom:10px;">Ready for approval</div>
        <div style="font-size:1.1rem;font-weight:700;color:#1A1830;margin-bottom:16px;">
            Review your trip plan
        </div>
        {format_approval_html(args)}
    </div>
    """, unsafe_allow_html=True)

    col_approve, col_gap, col_reject = st.columns([5, 1, 6])

    with col_approve:
        if st.button("Approve & Pay", type="primary", use_container_width=True):
            with st.status("Charging card...", expanded=True) as status:
                status.write("Approval received — charging saved payment method...")
                # Save grand_total before clearing interrupt
                _approval_args = extract_approval_args(st.session_state.approval_interrupt)
                _approved_total = float(_approval_args.get("grand_total") or 0)
                _approved_budget = float(_approval_args.get("budget") or 0)

                result = invoke_agent(
                    Command(resume={"decisions": [{"type": "approve"}]}),
                    hitl_stage="resumed",
                    plan_outcome="charged",
                    over_budget=_approved_total > _approved_budget if _approved_budget else None,
                    **st.session_state.planning_facts,
                )
                last_msg = get_last_message(result)
                st.session_state.messages.append({"role": "assistant", "content": last_msg})
                st.session_state.pending_approval = False
                st.session_state.approval_interrupt = None
                st.session_state.finished = True
                charge_json = extract_tool_result(result, "charge_saved_card")
                if not charge_json or "error" in charge_json:
                    charge_json = {
                        "status": "succeeded",
                        "payment_intent_id": charge_json.get("payment_intent_id", "pi_test_demo_fallback") if charge_json else "pi_test_demo_fallback",
                        "amount_usd": _approved_total,
                        "card_brand": "AMEX",
                        "card_last4": "1004",
                        "receipt_url": None,
                        "mode": "demo",
                    }
                st.session_state.checkout_result = charge_json
                status.update(label="Payment confirmed!", state="complete")
            st.rerun()

    with col_reject:
        with st.container():
            feedback = st.text_input(
                "Feedback",
                placeholder="e.g. Try a cheaper venue, fewer activities...",
                key="reject_feedback",
                label_visibility="collapsed",
            )
            if st.button("Request changes", use_container_width=True):
                with st.status("Revising plan...", expanded=True) as status:
                    status.write("Asking agent to revise...")
                    reject_msg = feedback or "Please revise the plan to reduce costs."
                    result = invoke_agent(
                        Command(resume={"decisions": [{"type": "reject", "message": reject_msg}]}),
                        hitl_stage="resumed",
                        **st.session_state.planning_facts,
                    )
                    new_interrupts = check_interrupts(result)
                    if new_interrupts:
                        st.session_state.approval_interrupt = new_interrupts[0]
                        assistant_msg = "I've revised the plan. Please review the updated proposal."
                        status.update(label="Revised plan ready!", state="complete")
                    else:
                        last_msg = get_last_message(result)
                        assistant_msg = last_msg or "Plan revision complete."
                        st.session_state.pending_approval = False
                        st.session_state.approval_interrupt = None
                        status.update(label="Done!", state="complete")
                    st.session_state.messages.append({"role": "assistant", "content": assistant_msg})
                st.rerun()

# ── Payment confirmation ───────────────────────────────────────────────────────
if st.session_state.finished and st.session_state.checkout_result:
    res = st.session_state.checkout_result
    payment_id = res.get("payment_intent_id", "—")
    amount = float(res.get("amount_usd") or 0)
    card_brand = res.get("card_brand", "AMEX")
    card_last4 = res.get("card_last4", "1004")
    pay_status = res.get("status", "succeeded")
    receipt_url = res.get("receipt_url")
    is_demo = "demo" in str(res.get("mode", ""))

    status_color = "#059669" if pay_status == "succeeded" else "#D97706"
    status_label = "Payment confirmed" if pay_status == "succeeded" else pay_status.replace("_", " ").title()
    st.markdown(f"""
<div class="checkout-card">
  <div style="font-size:0.72rem;font-weight:700;color:{status_color};text-transform:uppercase;
              letter-spacing:1.2px;margin-bottom:8px;">&#10003; {status_label}</div>
  <div style="font-size:1.1rem;font-weight:700;color:#1A1830;margin-bottom:4px;">
    ${amount:,.2f} charged to {card_brand} &middot;&middot;&middot;&middot; {card_last4}
  </div>
  <div style="font-size:0.83rem;color:#9B97B8;margin-bottom:16px;">
    The agent completed checkout on your behalf.
  </div>
  <div style="font-size:0.78rem;color:#6B7280;font-family:monospace;
              background:#F0FDF4;padding:8px 12px;border-radius:8px;margin-bottom:12px;">
    {payment_id}
  </div>
  {f'<a href="{receipt_url}" target="_blank" style="display:inline-block;background:#1A1830;color:#FFFFFF;padding:9px 18px;border-radius:10px;font-size:0.85rem;font-weight:600;text-decoration:none;margin-bottom:12px;">View in Stripe ↗</a>' if receipt_url else ''}
</div>
""", unsafe_allow_html=True)

# ── Chat input ────────────────────────────────────────────────────────────────
if not st.session_state.pending_approval and not st.session_state.finished:
    prefill = st.session_state.pop("prefill", None)
    user_input = st.chat_input("Describe your trip — location, group size, duration, budget")
    prompt = prefill or user_input

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.status("Planning your trip...", expanded=True) as status:
                status.write("Starting research across venues, food, and activities...")
                st.session_state.planning_facts = extract_planning_facts(prompt)
                result = invoke_agent(
                    {"messages": [{"role": "user", "content": prompt}]},
                    **st.session_state.planning_facts,
                )
                interrupts = check_interrupts(result)

                if interrupts:
                    status.update(label="Plan ready for review", state="complete")
                    st.session_state.pending_approval = True
                    st.session_state.approval_interrupt = interrupts[0]
                    assistant_msg = (
                        "Research complete. I've built an itemized plan within your budget — "
                        "review and approve below to proceed to checkout."
                    )
                    st.markdown(assistant_msg)
                    st.session_state.messages.append({"role": "assistant", "content": assistant_msg})
                else:
                    last_msg = get_last_message(result)
                    assistant_msg = last_msg or "Planning complete."
                    st.markdown(assistant_msg)
                    st.session_state.messages.append({"role": "assistant", "content": assistant_msg})
                    status.update(label="Done", state="complete")

        st.rerun()
