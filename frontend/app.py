# ─────────────────────────────────────────────
# APP — Streamlit entry point and navigation
# ─────────────────────────────────────────────

import streamlit as st
from utils.session import init_session
from pages.chat         import render_chat_page
from pages.guests       import render_guests_page
from pages.events       import render_events_page
from pages.message_logs import render_message_logs_page


# ─────────────────────────────────────────────
# PAGE CONFIG — must be first streamlit call
# ─────────────────────────────────────────────

st.set_page_config(
    page_title = "Planorama",
    page_icon  = "💍",
    layout     = "wide",
)


# ─────────────────────────────────────────────
# CUSTOM CSS — clean sidebar + chat styling
# ─────────────────────────────────────────────

def inject_css():
    st.markdown("""
        <style>
            /* sidebar nav buttons */
            .stButton > button {
                width: 100%;
                text-align: left;
                background: transparent;
                border: none;
                padding: 0.5rem 1rem;
                font-size: 0.95rem;
                border-radius: 8px;
            }
            .stButton > button:hover {
                background-color: #f0f2f6;
            }

            /* chat bubbles */
            .stChatMessage {
                border-radius: 12px;
                padding: 0.75rem;
            }

            /* hide default streamlit header */
            header[data-testid="stHeader"] {
                display: none;
            }

            /* sidebar branding */
            .sidebar-brand {
                font-size: 1.4rem;
                font-weight: 700;
                color: #e75480;
                padding: 1rem 0 0.5rem 0;
                letter-spacing: 0.5px;
            }
        </style>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SIDEBAR — navigation and session info
# ─────────────────────────────────────────────

def render_sidebar():
    with st.sidebar:
        st.markdown('<div class="sidebar-brand">💍 Planorama</div>', unsafe_allow_html=True)
        st.caption("Wedding Planner Assistant")
        st.divider()

        pages = {
            "💬 Chat":         "Chat",
            "👥 Guests":       "Guests",
            "📅 Events":       "Events",
            "📧 Email Logs":   "Email Logs",
        }

        for label, key in pages.items():
            if st.button(label, key=f"nav_{key}"):
                st.session_state.active_page = key

        st.divider()
        st.caption(f"Session: `{st.session_state.get('session_id', '')[:8]}...`")


# ─────────────────────────────────────────────
# ROUTER — render page based on active_page
# ─────────────────────────────────────────────

def render_active_page():
    page = st.session_state.get("active_page", "Chat")

    routes = {
        "Chat":       render_chat_page,
        "Guests":     render_guests_page,
        "Events":     render_events_page,
        "Email Logs": render_message_logs_page,
    }

    renderer = routes.get(page, render_chat_page)
    renderer()


# ─────────────────────────────────────────────
# MAIN — app bootstrap
# ─────────────────────────────────────────────

def main():
    inject_css()
    init_session()
    render_sidebar()
    render_active_page()


if __name__ == "__main__":
    main()