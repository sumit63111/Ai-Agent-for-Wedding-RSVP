# ─────────────────────────────────────────────
# WEBHOOKS — handle inbound email status events
# ─────────────────────────────────────────────

import logging
from django.utils import timezone
from .models import MessageLog

log = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# SUPPORTED EVENT TYPES from SendGrid
# ─────────────────────────────────────────────

SUPPORTED_EVENTS = {"delivered", "opened", "failed", "bounce", "dropped"}


# ─────────────────────────────────────────────
# process_webhook_event — update MessageLog for one event
# ─────────────────────────────────────────────

def process_webhook_event(event_data):
    event_type  = event_data.get("event", "").lower()
    provider_id = event_data.get("sg_message_id", "").split(".")[0]

    if not provider_id:
        log.warning(f"WEBHOOK | missing sg_message_id | data={event_data}")
        return {"success": False, "error": "Missing provider message ID"}

    if event_type not in SUPPORTED_EVENTS:
        log.info(f"WEBHOOK | unsupported event type '{event_type}' — skipping")
        return {"success": True, "skipped": True}

    try:
        msg = MessageLog.objects.get(provider_message_id=provider_id)
    except MessageLog.DoesNotExist:
        log.warning(f"WEBHOOK | no MessageLog found for provider_id={provider_id}")
        return {"success": False, "error": "MessageLog not found"}

    # ── update status fields ──────────────────
    if event_type == "delivered":
        msg.status       = "delivered"
        msg.delivered_at = timezone.now()

    elif event_type == "opened":
        msg.status    = "opened"
        msg.opened_at = timezone.now()

    elif event_type in {"failed", "bounce", "dropped"}:
        msg.status        = "failed"
        msg.failed_reason = event_data.get("reason", event_type)

    msg.save()
    log.info(f"WEBHOOK | updated msg_id={provider_id} → status={msg.status}")
    return {"success": True, "provider_message_id": provider_id, "new_status": msg.status}


# ─────────────────────────────────────────────
# process_webhook_batch — SendGrid sends array of events
# ─────────────────────────────────────────────

def process_webhook_batch(events):
    results = []
    for event_data in events:
        result = process_webhook_event(event_data)
        results.append(result)
    return results