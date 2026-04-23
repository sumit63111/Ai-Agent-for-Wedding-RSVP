# ─────────────────────────────────────────────
# SEED — load sample data from assignment PDF
# ─────────────────────────────────────────────

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from guests.models import Guest, Event, RSVP


# ─────────────────────────────────────────────
# GUESTS
# ─────────────────────────────────────────────

def seed_guests():
    guests_data = [
        {"id": 1, "first_name": "Rahul",  "last_name": "Mehta",  "phone": "9876543210", "group": "Bride", "plus_one_count": 1, "email": "rahul.mehta@example.com"},
        {"id": 2, "first_name": "Rahul",  "last_name": "Mehta",  "phone": "9876500000", "group": "Groom", "plus_one_count": 0, "email": "rahul.mehta2@example.com"},
        {"id": 3, "first_name": "Ananya", "last_name": "Shah",   "phone": "9876511111", "group": "Bride", "plus_one_count": 2, "email": "ananya.shah@example.com"},
        {"id": 4, "first_name": "Rhea",   "last_name": "Kapoor", "phone": "9876522222", "group": "Groom", "plus_one_count": 0, "email": "rhea.kapoor@example.com"},
        {"id": 5, "first_name": "Arjun",  "last_name": "Singh",  "phone": "9876533333", "group": "Bride", "plus_one_count": 0, "email": "arjun.singh@example.com"},
    ]

    for g in guests_data:
        guest, created = Guest.objects.get_or_create(
            email = g["email"],
            defaults = {
                "first_name":     g["first_name"],
                "last_name":      g["last_name"],
                "phone":          g["phone"],
                "group":          g["group"],
                "plus_one_count": g["plus_one_count"],
            }
        )
        status = "created" if created else "exists"
        print(f"  GUEST | {status} | {guest.full_name()}")

    return {g.first_name + g.last_name: g for g in Guest.objects.all()}


# ─────────────────────────────────────────────
# EVENTS
# ─────────────────────────────────────────────

def seed_events():
    events_data = [
        {"name": "Mehendi",   "date": "2026-05-10"},
        {"name": "Sangeet",   "date": "2026-05-11"},
        {"name": "Wedding",   "date": "2026-05-12"},
        {"name": "Reception", "date": "2026-05-13"},
    ]

    for e in events_data:
        event, created = Event.objects.get_or_create(
            name  = e["name"],
            defaults = {"date": e["date"]}
        )
        status = "created" if created else "exists"
        print(f"  EVENT | {status} | {event.name} on {event.date}")

    return {e.name: e for e in Event.objects.all()}


# ─────────────────────────────────────────────
# RSVPs
# ─────────────────────────────────────────────

def seed_rsvps():
    # format: (guest_id_from_pdf, event_name, status)
    rsvps_data = [
        (1, "Mehendi",   "accepted"),
        (1, "Wedding",   "accepted"),
        (1, "Reception", "pending"),
        (2, "Wedding",   "pending"),
        (2, "Reception", "accepted"),
        (3, "Mehendi",   "accepted"),
        (3, "Sangeet",   "accepted"),
        (3, "Wedding",   "pending"),
        (4, "Reception", "declined"),
        (5, "Wedding",   "pending"),
    ]

    guests = list(Guest.objects.all().order_by("id"))
    events = {e.name: e for e in Event.objects.all()}

    for guest_index, event_name, status in rsvps_data:
        try:
            guest = guests[guest_index - 1]
            event = events[event_name]
            rsvp, created = RSVP.objects.get_or_create(
                guest = guest,
                event = event,
                defaults = {"status": status}
            )
            action = "created" if created else "exists"
            print(f"  RSVP  | {action} | {guest.full_name()} → {event_name} → {status}")
        except IndexError:
            print(f"  RSVP  | SKIP | guest index {guest_index} not found")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("\n── Seeding Guests ──────────────────────")
    seed_guests()

    print("\n── Seeding Events ──────────────────────")
    seed_events()

    print("\n── Seeding RSVPs ───────────────────────")
    seed_rsvps()

    print("\n✅ Seed complete.\n")