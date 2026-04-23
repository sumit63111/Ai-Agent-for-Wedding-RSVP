# ─────────────────────────────────────────────
# MODELS — Guest, Event, RSVP
# ─────────────────────────────────────────────

from django.db import models


# ─────────────────────────────────────────────
# GUEST — person invited to the wedding
# ─────────────────────────────────────────────

class Guest(models.Model):

    GROUP_CHOICES = [
        ("Bride", "Bride"),
        ("Groom", "Groom"),
    ]

    first_name     = models.CharField(max_length=100)
    last_name      = models.CharField(max_length=100)
    email          = models.EmailField(unique=True)
    phone          = models.CharField(max_length=20, blank=True)
    group          = models.CharField(max_length=10, choices=GROUP_CHOICES)
    plus_one_count = models.PositiveIntegerField(default=0)
    created_at     = models.DateTimeField(auto_now_add=True)

    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return self.full_name()

    class Meta:
        ordering = ["first_name", "last_name"]


# ─────────────────────────────────────────────
# EVENT — individual wedding event (Mehendi, Sangeet etc.)
# ─────────────────────────────────────────────

class Event(models.Model):

    name       = models.CharField(max_length=100, unique=True)
    date       = models.DateField()
    venue      = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["date"]


# ─────────────────────────────────────────────
# RSVP — one row per guest per event
# ─────────────────────────────────────────────

class RSVP(models.Model):

    STATUS_CHOICES = [
        ("pending",  "Pending"),
        ("accepted", "Accepted"),
        ("declined", "Declined"),
    ]

    guest      = models.ForeignKey(Guest, on_delete=models.CASCADE, related_name="rsvps")
    event      = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="rsvps")
    status     = models.CharField(max_length=10, choices=STATUS_CHOICES, default="pending")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.guest} | {self.event} | {self.status}"

    class Meta:
        unique_together = ("guest", "event")
        ordering        = ["event", "guest"]