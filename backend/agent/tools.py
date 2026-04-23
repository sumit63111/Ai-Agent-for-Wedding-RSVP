# ─────────────────────────────────────────────
# TOOLS — 5 agent tools backed by real DB queries
# ─────────────────────────────────────────────

from guests.models import Guest, Event, RSVP
from messaging.email_service import send_email
from messaging.models import MessageLog
from audit.models import log_action


# ─────────────────────────────────────────────
# TOOL DEFINITIONS — passed to LLM as JSON schema
# ─────────────────────────────────────────────

# TOOL_DEFINITIONS = [
#     {
#         "name": "get_event_summary",
#         "description": "Get RSVP summary for a specific event. Returns accepted, pending, declined counts.",
#         "input_schema": {
#             "type": "object",
#             "properties": {
#                 "event_name": {
#                     "type": "string",
#                     "description": "Name of the event e.g. Wedding, Mehendi, Sangeet, Reception"
#                 }
#             },
#             "required": ["event_name"]
#         }
#     },
#     {
#         "name": "find_guest",
#         "description": "Search for a guest by name, email, or phone number.",
#         "input_schema": {
#             "type": "object",
#             "properties": {
#                 "query": {
#                     "type": "string",
#                     "description": "Search term — guest name, email, or phone"
#                 }
#             },
#             "required": ["query"]
#         }
#     },
#     {
#         "name": "update_guest_rsvp",
#         "description": "Update a guest RSVP status for a specific event.",
#         "input_schema": {
#             "type": "object",
#             "properties": {
#                 "guest_id":   {"type": "integer", "description": "Guest ID from find_guest"},
#                 "event_name": {"type": "string",  "description": "Event name"},
#                 "status":     {"type": "string",  "enum": ["accepted", "pending", "declined"]}
#             },
#             "required": ["guest_id", "event_name", "status"]
#         }
#     },
#     {
#         "name": "add_plus_one",
#         "description": "Update the plus one count for a guest.",
#         "input_schema": {
#             "type": "object",
#             "properties": {
#                 "guest_id": {"type": "integer", "description": "Guest ID"},
#                 "count":    {"type": "integer", "description": "Number of plus ones (0 or more)"}
#             },
#             "required": ["guest_id", "count"]
#         }
#     },
#     {
#         "name": "send_followup",
#         "description": "Send reminder emails to guests filtered by RSVP status for an event.",
#         "input_schema": {
#             "type": "object",
#             "properties": {
#                 "event_name":   {"type": "string", "description": "Event name"},
#                 "filter_type":  {"type": "string", "enum": ["pending", "declined", "all"]}
#             },
#             "required": ["event_name", "filter_type"]
#         }
#     }
# ]



# ─────────────────────────────────────────────
# TOOL DEFINITIONS — Azure OpenAI function calling format
# ─────────────────────────────────────────────

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_event_summary",
            "description": "Get RSVP summary for a specific event. Returns accepted, pending, declined counts.",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_name": {
                        "type": "string",
                        "description": "Name of the event e.g. Wedding, Mehendi, Sangeet, Reception"
                    }
                },
                "required": ["event_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "find_guest",
            "description": "Search for a guest by name, email, or phone number.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search term — guest name, email, or phone"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_guest_rsvp",
            "description": "Update a guest RSVP status for a specific event.",
            "parameters": {
                "type": "object",
                "properties": {
                    "guest_id":   {"type": "integer", "description": "Guest ID from find_guest"},
                    "event_name": {"type": "string",  "description": "Event name"},
                    "status":     {"type": "string",  "enum": ["accepted", "pending", "declined"]}
                },
                "required": ["guest_id", "event_name", "status"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "add_plus_one",
            "description": "Update the plus one count for a guest.",
            "parameters": {
                "type": "object",
                "properties": {
                    "guest_id": {"type": "integer", "description": "Guest ID"},
                    "count":    {"type": "integer", "description": "Number of plus ones"}
                },
                "required": ["guest_id", "count"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "send_followup",
            "description": "Send reminder emails to guests filtered by RSVP status for an event.",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_name":  {"type": "string", "description": "Event name"},
                    "filter_type": {"type": "string", "enum": ["pending", "declined", "all"]}
                },
                "required": ["event_name", "filter_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_guests_by_rsvp",
            "description": "List all guests with a specific RSVP status for an event. Use this when planner asks who accepted, who is pending, or who declined for an event.",
            "parameters": {
                "type": "object",
                "properties": {
                    "event_name": {
                        "type": "string",
                        "description": "Event name e.g. Wedding, Mehendi"
                    },
                    "status": {
                        "type": "string",
                        "enum": ["accepted", "pending", "declined"]
                    }
                },
                "required": ["event_name", "status"]
            }
        }
    },
]


# ─────────────────────────────────────────────
# get_event_summary — RSVP counts for one event
# ─────────────────────────────────────────────

def get_event_summary(event_name, session_id=""):
    try:
        event   = Event.objects.get(name__iexact=event_name)
        rsvps   = RSVP.objects.filter(event=event)
        summary = {
            "event_name": event.name,
            "date":       str(event.date),
            "total":      rsvps.count(),
            "accepted":   rsvps.filter(status="accepted").count(),
            "pending":    rsvps.filter(status="pending").count(),
            "declined":   rsvps.filter(status="declined").count(),
        }
        log_action("get_event_summary", {"event_name": event_name}, summary, session_id)
        return {"success": True, "data": summary}

    except Event.DoesNotExist:
        return {"success": False, "error": f"Event '{event_name}' not found."}


# ─────────────────────────────────────────────
# find_guest — search by name / email / phone
# ─────────────────────────────────────────────

def find_guest(query, session_id=""):
    guests = Guest.objects.filter(
        first_name__icontains=query
    ) | Guest.objects.filter(
        last_name__icontains=query
    ) | Guest.objects.filter(
        email__icontains=query
    ) | Guest.objects.filter(
        phone__icontains=query
    )

    guests = guests.distinct()

    if not guests.exists():
        return {"success": False, "error": f"No guest found for query '{query}'."}

    result = [
        {
            "id":        g.id,
            "full_name": g.full_name(),
            "email":     g.email,
            "phone":     g.phone,
            "group":     g.group,
            "plus_one_count": g.plus_one_count,
        }
        for g in guests
    ]

    log_action("find_guest", {"query": query}, {"count": len(result)}, session_id)
    return {"success": True, "data": result, "count": len(result)}


# ─────────────────────────────────────────────
# update_guest_rsvp — set status for guest + event
# ─────────────────────────────────────────────

def update_guest_rsvp(guest_id, event_name, status, session_id=""):
    try:
        guest = Guest.objects.get(id=guest_id)
        event = Event.objects.get(name__iexact=event_name)
        rsvp, _   = RSVP.objects.get_or_create(guest=guest, event=event)
        old_status = rsvp.status
        rsvp.status = status
        rsvp.save()

        result = {
            "guest":      guest.full_name(),
            "event":      event.name,
            "old_status": old_status,
            "new_status": status,
        }
        log_action("update_rsvp", {"guest_id": guest_id, "event_name": event_name, "status": status}, result, session_id)
        return {"success": True, "data": result}

    except Guest.DoesNotExist:
        return {"success": False, "error": f"Guest ID {guest_id} not found."}
    except Event.DoesNotExist:
        return {"success": False, "error": f"Event '{event_name}' not found."}


# ─────────────────────────────────────────────
# add_plus_one — update guest plus one count
# ─────────────────────────────────────────────

def add_plus_one(guest_id, count, session_id=""):
    try:
        guest = Guest.objects.get(id=guest_id)
        old   = guest.plus_one_count
        guest.plus_one_count = count
        guest.save()

        result = {"guest": guest.full_name(), "old_count": old, "new_count": count}
        log_action("add_plus_one", {"guest_id": guest_id, "count": count}, result, session_id)
        return {"success": True, "data": result}

    except Guest.DoesNotExist:
        return {"success": False, "error": f"Guest ID {guest_id} not found."}


# ─────────────────────────────────────────────
# send_followup — email guests by RSVP filter
# ─────────────────────────────────────────────

def send_followup(event_name, filter_type, session_id=""):
    try:
        event = Event.objects.get(name__iexact=event_name)
        rsvps = RSVP.objects.filter(event=event).select_related("guest")

        if filter_type != "all":
            rsvps = rsvps.filter(status=filter_type)

        if not rsvps.exists():
            return {"success": False, "error": f"No guests found with status '{filter_type}' for {event_name}."}

        sent_count  = 0
        failed_count = 0

        for rsvp in rsvps:
            result = send_email(
                guest=rsvp.guest,
                event=event,
                subject=f"Reminder: {event.name} on {event.date}",
                body=f"Hi {rsvp.guest.first_name}, this is a reminder for {event.name} on {event.date}. Please confirm your attendance.",
            )
            if result["success"]:
                sent_count += 1
            else:
                failed_count += 1

        summary = {"sent": sent_count, "failed": failed_count, "event": event_name, "filter": filter_type}
        log_action("send_followup", {"event_name": event_name, "filter_type": filter_type}, summary, session_id)
        return {"success": True, "data": summary}

    except Event.DoesNotExist:
        return {"success": False, "error": f"Event '{event_name}' not found."}



# ─────────────────────────────────────────────
# get_guests_by_rsvp — list guests by event + status
# ─────────────────────────────────────────────

def get_guests_by_rsvp(event_name, status, session_id=""):
    try:
        event = Event.objects.get(name__iexact=event_name)
        rsvps = RSVP.objects.filter(event=event, status=status).select_related("guest")

        if not rsvps.exists():
            return {"success": False, "error": f"No guests with status '{status}' for {event_name}."}

        guests = [
            {
                "id":        r.guest.id,
                "full_name": r.guest.full_name(),
                "email":     r.guest.email,
                "phone":     r.guest.phone,
                "group":     r.guest.group,
                "status":    r.status,
            }
            for r in rsvps
        ]

        result = {"event": event_name, "status": status, "count": len(guests), "guests": guests}
        log_action("get_guests_by_rsvp", {"event_name": event_name, "status": status}, result, session_id)
        return {"success": True, "data": result}

    except Event.DoesNotExist:
        return {"success": False, "error": f"Event '{event_name}' not found."}


# ─────────────────────────────────────────────
# TOOL DISPATCHER — routes tool name → function
# ─────────────────────────────────────────────

def dispatch_tool(tool_name, tool_input, session_id=""):
    handlers = {
        "get_event_summary": lambda i: get_event_summary(i["event_name"], session_id),
        "find_guest":        lambda i: find_guest(i["query"], session_id),
        "update_guest_rsvp": lambda i: update_guest_rsvp(i["guest_id"], i["event_name"], i["status"], session_id),
        "add_plus_one":      lambda i: add_plus_one(i["guest_id"], i["count"], session_id),
        "send_followup":     lambda i: send_followup(i["event_name"], i["filter_type"], session_id),
        "get_guests_by_rsvp": lambda i: get_guests_by_rsvp(i["event_name"], i["status"], session_id),
    }

    handler = handlers.get(tool_name)
    if not handler:
        return {"success": False, "error": f"Unknown tool: {tool_name}"}

    return handler(tool_input)