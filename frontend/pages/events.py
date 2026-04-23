# ─────────────────────────────────────────────
# PAGE — Events and RSVP summary view
# ─────────────────────────────────────────────

import streamlit as st
import pandas as pd
from utils.api_client import fetch_events, fetch_rsvps


# ─────────────────────────────────────────────
# render_events_page — main entry point
# ─────────────────────────────────────────────

def render_events_page():
    st.title("📅 Events")
    st.caption("Overview of all wedding events and their RSVP summaries.")

    events = _load_events()

    if not events:
        st.warning("No events found.")
        return

    _render_event_cards(events)
    _render_full_rsvp_table(events)


# ─────────────────────────────────────────────
# _load_events — fetch events from backend
# ─────────────────────────────────────────────

def _load_events():
    with st.spinner("Loading events..."):
        result = fetch_events()

    if "error" in result:
        st.error(f"Failed to load events: {result['error']}")
        return []

    return result.get("events", [])


# ─────────────────────────────────────────────
# _get_rsvp_summary — fetch RSVP counts per event
# ─────────────────────────────────────────────

def _get_rsvp_summary(event_name):
    result   = fetch_rsvps(event_name=event_name)
    rsvps    = result.get("rsvps", [])
    accepted = sum(1 for r in rsvps if r["status"] == "accepted")
    pending  = sum(1 for r in rsvps if r["status"] == "pending")
    declined = sum(1 for r in rsvps if r["status"] == "declined")
    return {"total": len(rsvps), "accepted": accepted, "pending": pending, "declined": declined}


# ─────────────────────────────────────────────
# _render_event_cards — metric cards per event
# ─────────────────────────────────────────────

def _render_event_cards(events):
    st.subheader("📊 RSVP Summary")

    cols = st.columns(len(events))

    for i, event in enumerate(events):
        summary = _get_rsvp_summary(event["name"])
        with cols[i]:
            st.markdown(f"### {event['name']}")
            st.caption(f"📆 {event['date']}")
            st.metric("Total",    summary["total"])
            st.metric("✅ Accepted", summary["accepted"])
            st.metric("⏳ Pending",  summary["pending"])
            st.metric("❌ Declined", summary["declined"])


# ─────────────────────────────────────────────
# _render_full_rsvp_table — detailed RSVP drill-down
# ─────────────────────────────────────────────

def _render_full_rsvp_table(events):
    st.divider()
    st.subheader("🔍 Drill Down")

    event_names = [e["name"] for e in events]
    selected    = st.selectbox("Select Event", event_names)

    if not selected:
        return

    result = fetch_rsvps(event_name=selected)

    if "error" in result:
        st.error(f"Failed to load RSVPs: {result['error']}")
        return

    rsvps = result.get("rsvps", [])

    if not rsvps:
        st.info("No RSVPs found for this event.")
        return

    df = pd.DataFrame(rsvps)
    display_cols = ["guest_name", "guest_email", "status", "updated_at"]
    df = df[[col for col in display_cols if col in df.columns]]
    df.columns = ["Guest", "Email", "Status", "Last Updated"]

    tab_all, tab_accepted, tab_pending, tab_declined = st.tabs([
        "All", "✅ Accepted", "⏳ Pending", "❌ Declined"
    ])

    with tab_all:
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tab_accepted:
        st.dataframe(df[df["Status"] == "accepted"], use_container_width=True, hide_index=True)

    with tab_pending:
        st.dataframe(df[df["Status"] == "pending"], use_container_width=True, hide_index=True)

    with tab_declined:
        st.dataframe(df[df["Status"] == "declined"], use_container_width=True, hide_index=True)