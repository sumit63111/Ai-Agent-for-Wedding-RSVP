# ─────────────────────────────────────────────
# URLS — api app routes
# ─────────────────────────────────────────────

from django.urls import path
from . import views

urlpatterns = [

    # ── agent ────────────────────────────────
    path("chat/",                       views.chat,             name="chat"),

    # ── data views ───────────────────────────
    path("guests/",                     views.guest_list,       name="guest-list"),
    path("events/",                     views.event_list,       name="event-list"),
    path("rsvps/",                      views.rsvp_list,        name="rsvp-list"),
    path("message-logs/",               views.message_log_list, name="message-log-list"),

    # ── webhooks ─────────────────────────────
    path("webhooks/email/status/",      views.email_webhook,    name="email-webhook"),
]