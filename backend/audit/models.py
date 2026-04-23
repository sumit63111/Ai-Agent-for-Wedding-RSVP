# ─────────────────────────────────────────────
# MODELS — AuditLog (every agent action recorded)
# ─────────────────────────────────────────────

from django.db import models


# ─────────────────────────────────────────────
# AUDIT LOG — immutable record of what the agent did
# ─────────────────────────────────────────────

class AuditLog(models.Model):

    ACTION_CHOICES = [
        ("get_event_summary",  "Get Event Summary"),
        ("find_guest",         "Find Guest"),
        ("update_rsvp",        "Update RSVP"),
        ("add_plus_one",       "Add Plus One"),
        ("send_followup",      "Send Followup"),
        ("webhook_received",   "Webhook Received"),
    ]

    action      = models.CharField(max_length=50, choices=ACTION_CHOICES)
    payload     = models.JSONField(default=dict)       # what was passed in
    result      = models.JSONField(default=dict)       # what came back
    triggered_by = models.CharField(max_length=100, default="agent")
    session_id  = models.CharField(max_length=100, blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} | {self.created_at:%Y-%m-%d %H:%M}"

    class Meta:
        ordering = ["-created_at"]


# ─────────────────────────────────────────────
# HELPER — write an audit entry in one line
# ─────────────────────────────────────────────

def log_action(action, payload=None, result=None, session_id=""):
    AuditLog.objects.create(
        action      = action,
        payload     = payload or {},
        result      = result  or {},
        session_id  = session_id,
    )