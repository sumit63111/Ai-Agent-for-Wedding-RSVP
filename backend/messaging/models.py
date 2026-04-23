# ─────────────────────────────────────────────
# MODELS — MessageLog (email tracking)
# ─────────────────────────────────────────────

from django.db import models
from guests.models import Guest, Event


# ─────────────────────────────────────────────
# MESSAGE LOG — one row per email sent
# ─────────────────────────────────────────────

class MessageLog(models.Model):

    STATUS_CHOICES = [
        ("queued",    "Queued"),
        ("sent",      "Sent"),
        ("delivered", "Delivered"),
        ("opened",    "Opened"),
        ("failed",    "Failed"),
    ]

    guest               = models.ForeignKey(Guest, on_delete=models.CASCADE, related_name="messages")
    event               = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="messages")
    recipient_email     = models.EmailField()
    subject             = models.CharField(max_length=255)
    body                = models.TextField()
    status              = models.CharField(max_length=10, choices=STATUS_CHOICES, default="queued")
    provider_message_id = models.CharField(max_length=255, blank=True, null=True)
    sent_at             = models.DateTimeField(null=True, blank=True)
    delivered_at        = models.DateTimeField(null=True, blank=True)
    opened_at           = models.DateTimeField(null=True, blank=True)
    failed_reason       = models.TextField(blank=True, null=True)
    created_at          = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.recipient_email} | {self.event} | {self.status}"

    class Meta:
        ordering = ["-created_at"]