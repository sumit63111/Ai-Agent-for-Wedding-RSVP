# ─────────────────────────────────────────────
# PAGE — Chat interface with Planorama agent
# ─────────────────────────────────────────────

import streamlit as st
from utils.api_client import send_chat_message
from utils.session import (
    append_user_message,
    append_agent_message,
    update_history,
    clear_session,
    get_session_id,
)


# ─────────────────────────────────────────────
# render_chat_page — main entry point for this page
# ─────────────────────────────────────────────

def render_chat_page():
    st.title("💬 Planorama Assistant")
    st.caption("Ask me anything about your guests, RSVPs, or send reminders.")

    _render_clear_button()
    _render_message_history()
    _render_chat_input()


# ─────────────────────────────────────────────
# _render_clear_button — reset conversation
# ─────────────────────────────────────────────

def _render_clear_button():
    col1, col2 = st.columns([8, 1])
    with col2:
        if st.button("🗑️ Clear", use_container_width=True):
            clear_session()
            st.rerun()


# ─────────────────────────────────────────────
# _render_message_history — display all turns
# ─────────────────────────────────────────────

def _render_message_history():
    messages = st.session_state.get("messages_display", [])

    if not messages:
        st.info("👋 Start by asking something like:\n\n"
                "- *How many guests accepted for Wedding?*\n"
                "- *Show pending guests for Sangeet*\n"
                "- *Mark Rahul as attending Wedding*\n"
                "- *Send reminders to pending guests for Reception*")
        return

    for msg in messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])


# ─────────────────────────────────────────────
# _render_chat_input — handle user input + agent call
# ─────────────────────────────────────────────

def _render_chat_input():
    user_input = st.chat_input("Type your message...")

    if not user_input:
        return

    # show user message immediately
    append_user_message(user_input)
    with st.chat_message("user"):
        st.markdown(user_input)

    # call backend agent
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = send_chat_message(
                message    = user_input,
                history    = st.session_state.get("chat_history", []),
                session_id = get_session_id(),
            )

        if "error" in response:
            reply = f"⚠️ Error: {response['error']}"
        else:
            reply = response.get("reply", "No response from agent.")
            update_history(response.get("history", []))

        append_agent_message(reply)
        st.markdown(reply)