# ─────────────────────────────────────────────
# VIEWS — /api/chat/ and /api/webhooks/email/status/
# ─────────────────────────────────────────────

import json
import logging
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

log = logging.getLogger(__name__)


# ─────────────────────────────────────────────
# POST /api/chat/ — main agent endpoint
# ─────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST"])
def chat(request):
    from agent.runner import run_agent, build_user_message

    try:
        body       = json.loads(request.body)
        user_text  = body.get("message", "").strip()
        history    = body.get("history", [])
        session_id = body.get("session_id", "")

        if not user_text:
            return JsonResponse({"error": "message is required"}, status=400)

        history.append(build_user_message(user_text))
        reply, updated_history = run_agent(history, session_id)
        safe_history = _sanitise_history(updated_history)

        return JsonResponse({"reply": reply, "history": safe_history})

    except Exception as e:
        log.error(f"CHAT VIEW ERROR | {str(e)}")
        return JsonResponse({"error": str(e)}, status=500)


# ─────────────────────────────────────────────
# POST /api/webhooks/email/status/ — SendGrid webhook
# ─────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST"])
def email_webhook(request):
    from messaging.webhooks import process_webhook_batch

    try:
        events  = json.loads(request.body)
        results = process_webhook_batch(events)
        return JsonResponse({"processed": len(results), "results": results})

    except Exception as e:
        log.error(f"WEBHOOK VIEW ERROR | {str(e)}")
        return JsonResponse({"error": str(e)}, status=500)


# ─────────────────────────────────────────────
# GET /api/guests/ — list all guests
# ─────────────────────────────────────────────

@require_http_methods(["GET"])
def guest_list(request):
    from guests.models import Guest
    from guests.serializers import GuestSerializer

    query  = request.GET.get("q", "")
    guests = Guest.objects.all()

    if query:
        guests = guests.filter(first_name__icontains=query) | \
                 guests.filter(last_name__icontains=query)  | \
                 guests.filter(email__icontains=query)
        guests = guests.distinct()

    data = GuestSerializer(guests, many=True).data
    return JsonResponse({"guests": list(data)})


# ─────────────────────────────────────────────
# GET /api/events/ — list all events
# ─────────────────────────────────────────────

@require_http_methods(["GET"])
def event_list(request):
    from guests.models import Event
    from guests.serializers import EventSerializer

    events = Event.objects.all()
    data   = EventSerializer(events, many=True).data
    return JsonResponse({"events": list(data)})


# ─────────────────────────────────────────────
# GET /api/rsvps/ — list RSVPs, filter by event or status
# ─────────────────────────────────────────────

@require_http_methods(["GET"])
def rsvp_list(request):
    from guests.models import RSVP
    from guests.serializers import RSVPSerializer

    rsvps      = RSVP.objects.select_related("guest", "event").all()
    event_name = request.GET.get("event", "")
    status     = request.GET.get("status", "")

    if event_name:
        rsvps = rsvps.filter(event__name__iexact=event_name)
    if status:
        rsvps = rsvps.filter(status=status)

    data = RSVPSerializer(rsvps, many=True).data
    return JsonResponse({"rsvps": list(data)})


# ─────────────────────────────────────────────
# GET /api/message-logs/ — email delivery logs
# ─────────────────────────────────────────────

@require_http_methods(["GET"])
def message_log_list(request):
    from messaging.models import MessageLog

    logs = MessageLog.objects.select_related("guest", "event").all()[:100]
    data = [
        {
            "id":                  m.id,
            "guest":               m.guest.full_name(),
            "event":               m.event.name,
            "recipient_email":     m.recipient_email,
            "subject":             m.subject,
            "status":              m.status,
            "provider_message_id": m.provider_message_id,
            "sent_at":             str(m.sent_at)      if m.sent_at      else None,
            "delivered_at":        str(m.delivered_at) if m.delivered_at else None,
            "opened_at":           str(m.opened_at)    if m.opened_at    else None,
            "failed_reason":       m.failed_reason,
        }
        for m in logs
    ]
    return JsonResponse({"logs": data})


# ─────────────────────────────────────────────
# _sanitise_history — strip anthropic SDK objects
# ─────────────────────────────────────────────

def _sanitise_history(history):
    safe = []
    for msg in history:
        if isinstance(msg, dict):
            safe.append(msg)
        else:
            safe.append({"role": "assistant", "content": str(msg)})
    return safe