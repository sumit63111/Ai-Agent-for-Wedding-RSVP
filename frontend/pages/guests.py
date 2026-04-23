# ─────────────────────────────────────────────
# PAGE — Guests view with search and RSVP status
# ─────────────────────────────────────────────

import streamlit as st
import pandas as pd
from utils.api_client import fetch_guests, fetch_rsvps


# ─────────────────────────────────────────────
# render_guests_page — main entry point
# ─────────────────────────────────────────────

def render_guests_page():
    st.title("👥 Guests")
    st.caption("Search and browse all invited guests.")

    query  = _render_search_bar()
    guests = _load_guests(query)

    if not guests:
        st.warning("No guests found.")
        return

    _render_guest_table(guests)
    _render_rsvp_filter_section()


# ─────────────────────────────────────────────
# _render_search_bar — text input for guest search
# ─────────────────────────────────────────────

def _render_search_bar():
    return st.text_input("🔍 Search by name, email or phone", placeholder="e.g. Rahul")


# ─────────────────────────────────────────────
# _load_guests — fetch from backend
# ─────────────────────────────────────────────

def _load_guests(query=""):
    with st.spinner("Loading guests..."):
        result = fetch_guests(query)

    if "error" in result:
        st.error(f"Failed to load guests: {result['error']}")
        return []

    return result.get("guests", [])


# ─────────────────────────────────────────────
# _render_guest_table — display guests as dataframe
# ─────────────────────────────────────────────

def _render_guest_table(guests):
    df = pd.DataFrame(guests)

    display_cols = ["id", "full_name", "email", "phone", "group", "plus_one_count"]
    df = df[[col for col in display_cols if col in df.columns]]
    df.columns = ["ID", "Name", "Email", "Phone", "Group", "Plus Ones"]

    st.dataframe(df, use_container_width=True, hide_index=True)
    st.caption(f"Total: {len(guests)} guest(s)")


# ─────────────────────────────────────────────
# _render_rsvp_filter_section — RSVPs by event + status
# ─────────────────────────────────────────────

def _render_rsvp_filter_section():
    st.divider()
    st.subheader("📋 RSVP Status by Event")

    col1, col2 = st.columns(2)

    with col1:
        event_name = st.selectbox(
            "Event",
            ["", "Mehendi", "Sangeet", "Wedding", "Reception"],
            index=0
        )
    with col2:
        status = st.selectbox(
            "Status",
            ["", "accepted", "pending", "declined"],
            index=0
        )

    if not event_name and not status:
        return

    with st.spinner("Loading RSVPs..."):
        result = fetch_rsvps(event_name=event_name, status=status)

    if "error" in result:
        st.error(f"Failed to load RSVPs: {result['error']}")
        return

    rsvps = result.get("rsvps", [])

    if not rsvps:
        st.info("No RSVPs found for selected filters.")
        return

    df = pd.DataFrame(rsvps)
    display_cols = ["guest_name", "guest_email", "event_name", "status", "updated_at"]
    df = df[[col for col in display_cols if col in df.columns]]
    df.columns = ["Guest", "Email", "Event", "Status", "Last Updated"]

    # colour code status
    def colour_status(val):
        colours = {
            "accepted": "background-color: #d4edda; color: #155724",
            "pending":  "background-color: #fff3cd; color: #856404",
            "declined": "background-color: #f8d7da; color: #721c24",
        }
        return colours.get(val, "")

    styled = df.style.applymap(colour_status, subset=["Status"])
    st.dataframe(styled, use_container_width=True, hide_index=True)
    st.caption(f"Total: {len(rsvps)} RSVP(s)")