# ─────────────────────────────────────────────
# API CLIENT — all HTTP calls to Django backend
# ─────────────────────────────────────────────

import os
import requests
import logging

log = logging.getLogger(__name__)

BASE_URL = os.getenv("BACKEND_URL", "http://localhost:8000/api")


# ─────────────────────────────────────────────
# _get — generic GET helper
# ─────────────────────────────────────────────

def _get(endpoint, params=None):
    try:
        response = requests.get(f"{BASE_URL}/{endpoint}", params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        log.error(f"GET {endpoint} failed | {str(e)}")
        return {"error": str(e)}


# ─────────────────────────────────────────────
# _post — generic POST helper
# ─────────────────────────────────────────────

def _post(endpoint, payload):
    try:
        response = requests.post(f"{BASE_URL}/{endpoint}", json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        log.error(f"POST {endpoint} failed | {str(e)}")
        return {"error": str(e)}


# ─────────────────────────────────────────────
# send_chat_message — call agent with history
# ─────────────────────────────────────────────

def send_chat_message(message, history, session_id):
    return _post("chat/", {
        "message":    message,
        "history":    history,
        "session_id": session_id,
    })


# ─────────────────────────────────────────────
# fetch_guests — get all guests, optional search
# ─────────────────────────────────────────────

def fetch_guests(query=""):
    params = {"q": query} if query else {}
    return _get("guests/", params)


# ─────────────────────────────────────────────
# fetch_events — get all events
# ─────────────────────────────────────────────

def fetch_events():
    return _get("events/")


# ─────────────────────────────────────────────
# fetch_rsvps — get RSVPs with optional filters
# ─────────────────────────────────────────────

def fetch_rsvps(event_name="", status=""):
    params = {}
    if event_name:
        params["event"] = event_name
    if status:
        params["status"] = status
    return _get("rsvps/", params)


# ─────────────────────────────────────────────
# fetch_message_logs — get email delivery logs
# ─────────────────────────────────────────────

def fetch_message_logs():
    return _get("message-logs/")