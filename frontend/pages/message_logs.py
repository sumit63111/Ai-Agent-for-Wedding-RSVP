# ─────────────────────────────────────────────
# PAGE — Email delivery logs and status tracker
# ─────────────────────────────────────────────

import streamlit as st
import pandas as pd
from utils.api_client import fetch_message_logs


# ─────────────────────────────────────────────
# render_message_logs_page — main entry point
# ─────────────────────────────────────────────

def render_message_logs_page():
    st.title("📧 Email Logs")
    st.caption("Track all emails sent to guests — delivery status, opens, failures.")

    logs = _load_logs()

    if not logs:
        st.info("No emails sent yet.")
        return

    _render_summary_metrics(logs)
    _render_logs_table(logs)


# ─────────────────────────────────────────────
# _load_logs — fetch message logs from backend
# ─────────────────────────────────────────────

def _load_logs():
    with st.spinner("Loading email logs..."):
        result = fetch_message_logs()

    if "error" in result:
        st.error(f"Failed to load logs: {result['error']}")
        return []

    return result.get("logs", [])


# ─────────────────────────────────────────────
# _render_summary_metrics — top level counts
# ─────────────────────────────────────────────

def _render_summary_metrics(logs):
    total     = len(logs)
    sent      = sum(1 for l in logs if l["status"] == "sent")
    delivered = sum(1 for l in logs if l["status"] == "delivered")
    opened    = sum(1 for l in logs if l["status"] == "opened")
    failed    = sum(1 for l in logs if l["status"] == "failed")

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total",     total)
    col2.metric("📤 Sent",   sent)
    col3.metric("✅ Delivered", delivered)
    col4.metric("👁️ Opened",  opened)
    col5.metric("❌ Failed",  failed)

    st.divider()


# ─────────────────────────────────────────────
# _render_logs_table — full logs with status filter
# ─────────────────────────────────────────────

def _render_logs_table(logs):
    status_filter = st.selectbox(
        "Filter by Status",
        ["all", "sent", "delivered", "opened", "failed"],
        index=0
    )

    filtered = logs if status_filter == "all" else [
        l for l in logs if l["status"] == status_filter
    ]

    if not filtered:
        st.info(f"No logs with status '{status_filter}'.")
        return

    df = pd.DataFrame(filtered)

    display_cols = [
        "guest", "event", "recipient_email",
        "subject", "status", "sent_at",
        "delivered_at", "opened_at", "failed_reason"
    ]
    df = df[[col for col in display_cols if col in df.columns]]
    df.columns = [
        "Guest", "Event", "Email",
        "Subject", "Status", "Sent At",
        "Delivered At", "Opened At", "Failed Reason"
    ]

    def colour_status(val):
        colours = {
            "sent":      "background-color: #cce5ff; color: #004085",
            "delivered": "background-color: #d4edda; color: #155724",
            "opened":    "background-color: #d1ecf1; color: #0c5460",
            "failed":    "background-color: #f8d7da; color: #721c24",
        }
        return colours.get(val, "")

    styled = df.style.applymap(colour_status, subset=["Status"])
    st.dataframe(styled, use_container_width=True, hide_index=True)
    st.caption(f"Showing {len(filtered)} of {len(logs)} log(s)")