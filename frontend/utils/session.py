# ─────────────────────────────────────────────
# SESSION — Streamlit session state management
# ─────────────────────────────────────────────

import uuid
import streamlit as st


# ─────────────────────────────────────────────
# init_session — called once at app startup
# ─────────────────────────────────────────────

def init_session():
    if "session_id" not in st.session_state:
        st.session_state.session_id = str(uuid.uuid4())

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    if "messages_display" not in st.session_state:
        st.session_state.messages_display = []

    if "pending_confirmation" not in st.session_state:
        st.session_state.pending_confirmation = False

    if "active_page" not in st.session_state:
        st.session_state.active_page = "Chat"


# ─────────────────────────────────────────────
# append_user_message — add user turn to display
# ─────────────────────────────────────────────

def append_user_message(text):
    st.session_state.messages_display.append({
        "role":    "user",
        "content": text,
    })


# ─────────────────────────────────────────────
# append_agent_message — add agent reply to display
# ─────────────────────────────────────────────

def append_agent_message(text):
    st.session_state.messages_display.append({
        "role":    "assistant",
        "content": text,
    })


# ─────────────────────────────────────────────
# update_history — sync backend conversation history
# ─────────────────────────────────────────────

def update_history(new_history):
    st.session_state.chat_history = new_history


# ─────────────────────────────────────────────
# clear_session — reset chat but keep session_id
# ─────────────────────────────────────────────

def clear_session():
    st.session_state.chat_history      = []
    st.session_state.messages_display  = []
    st.session_state.pending_confirmation = False


# ─────────────────────────────────────────────
# get_session_id — returns current session ID
# ─────────────────────────────────────────────

def get_session_id():
    return st.session_state.get("session_id", "")