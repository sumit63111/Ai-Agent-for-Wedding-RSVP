# ─────────────────────────────────────────────
# EMAIL SERVICE — SendGrid or simulated sender
# ─────────────────────────────────────────────

import os
import uuid
import logging
from django.utils import timezone
from django.conf import settings

log = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# send_email — single entry point for all emails
# ─────────────────────────────────────────────

def send_email(guest, event, subject, body):
    if settings.SIMULATE_EMAIL:
        return _simulate_send(guest, event, subject, body)
    return _sendgrid_send(guest, event, subject, body)


# ─────────────────────────────────────────────
# _simulate_send — logs email without sending
# ─────────────────────────────────────────────

def _simulate_send(guest, event, subject, body):
    from messaging.models import MessageLog

    fake_id = f"sim_{uuid.uuid4().hex[:12]}"

    log_entry = MessageLog.objects.create(
        guest               = guest,
        event               = event,
        recipient_email     = guest.email,
        subject             = subject,
        body                = body,
        status              = "sent",
        provider_message_id = fake_id,
        sent_at             = timezone.now(),
    )

    log.info(f"SIMULATED EMAIL | to={guest.email} | subject={subject} | msg_id={fake_id}")
    return {"success": True, "provider_message_id": fake_id, "simulated": True}


# ─────────────────────────────────────────────
# _sendgrid_send — real SendGrid API call
# ─────────────────────────────────────────────

def _sendgrid_send(guest, event, subject, body):
    from messaging.models import MessageLog
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail

    try:
        message = Mail(
            from_email    = settings.DEFAULT_FROM_EMAIL,
            to_emails     = guest.email,
            subject       = subject,
            plain_text_content = body,
        )

        sg       = SendGridAPIClient(settings.SENDGRID_API_KEY)
        response = sg.send(message)

        provider_id = response.headers.get("X-Message-Id", uuid.uuid4().hex)

        MessageLog.objects.create(
            guest               = guest,
            event               = event,
            recipient_email     = guest.email,
            subject             = subject,
            body                = body,
            status              = "sent",
            provider_message_id = provider_id,
            sent_at             = timezone.now(),
        )

        log.info(f"SENDGRID SENT | to={guest.email} | msg_id={provider_id}")
        return {"success": True, "provider_message_id": provider_id}

    except Exception as e:
        log.error(f"SENDGRID FAILED | to={guest.email} | error={str(e)}")

        MessageLog.objects.create(
            guest           = guest,
            event           = event,
            recipient_email = guest.email,
            subject         = subject,
            body            = body,
            status          = "failed",
            failed_reason   = str(e),
        )

        return {"success": False, "error": str(e)}