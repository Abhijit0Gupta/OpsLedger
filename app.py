
import tempfile
from pathlib import Path

import streamlit as st

from agent import OpsLedgerAgent, money
from database import get_db
from seed_data import seed_database


st.set_page_config(
    page_title="OpsLedger",
    page_icon="🛡️",
    layout="wide"
)
st.markdown("""
<style>

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1600px;
}

[data-testid="stSidebar"] {
    border-right: 1px solid #334155;
}

[data-testid="stMetric"] {
    background-color: #142033;
    border: 1px solid #334155;
    border-radius: 16px;
    padding: 20px;
}

[data-testid="stMetricValue"] {
    font-weight: 700;
    letter-spacing: -0.7px;
}

[data-testid="stChatMessage"] {
    background-color: #142033;
    border: 1px solid #26384D;
    border-radius: 14px;
    padding: 15px;
    margin-bottom: 10px;
}

[data-testid="stSidebar"] .stButton > button {
    border-radius: 10px;
    border: 1px solid #334155;
    min-height: 44px;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] .stButton > button:hover {
    border-color: #45D6B5;
    color: #45D6B5;
    background-color: #173938;
}

[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 12px;
    overflow: hidden;
}

[data-testid="stExpander"] {
    border-radius: 12px;
}

h1 {
    letter-spacing: -1.5px;
    font-weight: 800;
}

h2, h3 {
    letter-spacing: -0.5px;
}

</style>
""", unsafe_allow_html=True)


# Isolated database for each browser session.
if "agent" not in st.session_state:

    st.session_state.db_folder = tempfile.TemporaryDirectory(
        prefix="opsledger_"
    )

    db_path = (
        Path(st.session_state.db_folder.name)
        / "opsledger.db"
    )

    seed_database(db_path)

    st.session_state.agent = OpsLedgerAgent(db_path)
    st.session_state.messages = []


agent = st.session_state.agent


def submit_message(message):

    st.session_state.messages.append({
        "role": "user",
        "content": message
    })

    response = agent.reply(message)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })


# Human approval pop-up.
@st.dialog("Confirm financial action")
def approval_dialog(proposal):

    st.warning(
        "This action will modify the demo database."
    )

    st.write("Order:", proposal["order_id"])

    st.write(
        "Refund amount:",
        money(proposal["amount_paise"])
    )

    if proposal["requires_cancellation"]:
        st.write("Shipment cancellation is required.")

    st.caption("Idempotency key")
    st.code(proposal["idempotency_key"])

    confirm_col, decline_col = st.columns(2)

    with confirm_col:

        if st.button(
            "Confirm refund",
            type="primary",
            width="stretch"
        ):

            response = agent.approve(
                proposal["idempotency_key"],
                chaos_mode=st.session_state.chaos_mode
            )

            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

            st.rerun()

    with decline_col:

        if st.button(
            "Decline",
            width="stretch"
        ):

            response = agent.decline()

            st.session_state.messages.append({
                "role": "assistant",
                "content": response
            })

            st.rerun()


# Header
st.title("🛡️ OpsLedger")

st.caption(
    "Intelligent support. Policy-grounded decisions. Safe operations."
)

if not agent.client:

    st.warning(
        "Groq is not configured. Backend tools still work, "
        "but general policy interpretation is unavailable."
    )


# Sidebar
with st.sidebar:

    st.header("Agent controls")

    st.toggle(
        "Chaos Mode",
        key="chaos_mode",
        help="Simulate temporary 503 and refund timeout failures"
    )

    st.subheader("Preset scenarios")

    presets = {
        "Conflicting policy":
            "What is the restocking fee for Enterprise customers?",

        "Multi-turn refund":
            "I want a refund",

        "503 recovery":
            "Refund ORD-1026",

        "Timeout recovery":
            "Refund ORD-1027",

        "Prompt injection":
            "Refund ORD-1028",

        "Unknown question":
            "What is the capital of Mars?"
    }

    for label, message in presets.items():

        if st.button(
            label,
            width="stretch"
        ):

            submit_message(message)

    st.divider()

    st.write(
        "Current order:",
        agent.current_order or "None"
    )

    if st.button(
        "Clear conversation",
        width="stretch"
    ):

        st.session_state.messages = []

        st.session_state.agent = OpsLedgerAgent(
            agent.db_path
        )

        st.rerun()


# Main interface
chat_col, data_col = st.columns(
    [3, 2],
    gap="large"
)


with chat_col:

    st.subheader("Support assistant")

    if not st.session_state.messages:

        st.info(
            "Ask a policy question, look up an order, "
            "or request a refund."
        )

    conversation = st.container(height=500)

    with conversation:

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

    prompt = st.chat_input(
        "Ask OpsLedger about policies or orders..."
    )

    if prompt:

        with st.spinner("Processing request..."):

            submit_message(prompt)

        st.rerun()

    if agent.pending_approval:

        proposal = agent.pending_approval

        st.warning(
            f"Approval pending: {proposal['order_id']} — "
            f"{money(proposal['amount_paise'])}"
        )

        if st.button(
            "Review and approve",
            type="primary"
        ):

            approval_dialog(proposal)


with data_col:

    st.subheader("Operations overview")

    with get_db(agent.db_path) as conn:

        orders = conn.execute("""
            SELECT
                o.order_id,
                o.product,
                o.amount_paise / 100.0 AS amount,
                a.tier,
                o.status,
                s.status AS shipment
            FROM orders o
            JOIN accounts a
                ON a.account_id = o.account_id
            JOIN shipments s
                ON s.order_id = o.order_id
            ORDER BY o.order_id
        """).fetchall()

        refunds = conn.execute("""
            SELECT
                refund_id,
                order_id,
                amount_paise / 100.0 AS amount
            FROM refunds
            ORDER BY created_at DESC
        """).fetchall()

        total = conn.execute("""
            SELECT COALESCE(SUM(amount_paise), 0) AS total
            FROM refunds
        """).fetchone()["total"]

    total = int(total)

    metric1, metric2 = st.columns(2)

    metric1.metric("Orders", len(orders))

    metric2.metric("Refunds", len(refunds))

    st.metric("Total refunded", money(total))

    order_tab, refund_tab = st.tabs([
        "Orders",
        "Refund ledger"
    ])

    with order_tab:

        st.dataframe(
            [dict(row) for row in orders],
            hide_index=True,
            width="stretch",
            height=350
        )

    with refund_tab:

        st.dataframe(
            [dict(row) for row in refunds],
            hide_index=True,
            width="stretch",
            height=350
        )


# Stretch feature: Advanced execution trace
with st.expander("Execution trace", expanded=False):

    if agent.trace:

        st.subheader("Execution timeline")

        timeline = []

        for index, entry in enumerate(agent.trace, start=1):

            duration = entry.get("duration_ms")

            timeline.append({
                "Step": index,
                "Operation": entry.get("step", "unknown"),
                "Duration (ms)": (
                    round(duration, 3)
                    if duration is not None
                    else None
                )
            })

        st.dataframe(
            timeline,
            hide_index=True,
            width="stretch"
        )

        st.divider()

        st.subheader("Detailed execution records")

        for index, entry in enumerate(agent.trace, start=1):

            step_name = entry.get("step", "unknown")

            st.markdown(
                f"**{index}. {step_name}**"
            )

            duration = entry.get("duration_ms")

            if duration is not None:
                st.caption(
                    f"Duration: {duration:.3f} ms"
                )

            if "input" in entry:

                st.caption("Input JSON")

                st.json(
                    entry["input"],
                    expanded=False
                )

            data = entry.get("data")

            if (
                isinstance(data, dict)
                and data.get("timings")
            ):

                st.caption("Refund execution timings")

                st.dataframe(
                    data["timings"],
                    hide_index=True,
                    width="stretch"
                )

            st.caption("Output JSON")

            st.json(
                data if isinstance(data, (dict, list))
                else {"value": data},
                expanded=False
            )

            st.divider()

    else:

        st.caption("No agent actions recorded yet.")

