# ─────────────────────────────────────────────
# SERIALIZERS — Guest, Event, RSVP
# ─────────────────────────────────────────────

from rest_framework import serializers
from .models import Guest, Event, RSVP


# ─────────────────────────────────────────────
# GUEST SERIALIZER
# ─────────────────────────────────────────────

class GuestSerializer(serializers.ModelSerializer):

    full_name = serializers.SerializerMethodField()

    def get_full_name(self, obj):
        return obj.full_name()

    class Meta:
        model  = Guest
        fields = [
            "id", "first_name", "last_name", "full_name",
            "email", "phone", "group", "plus_one_count", "created_at"
        ]


# ─────────────────────────────────────────────
# EVENT SERIALIZER
# ─────────────────────────────────────────────

class EventSerializer(serializers.ModelSerializer):

    class Meta:
        model  = Event
        fields = ["id", "name", "date", "venue", "created_at"]


# ─────────────────────────────────────────────
# RSVP SERIALIZER — includes guest + event detail
# ─────────────────────────────────────────────

class RSVPSerializer(serializers.ModelSerializer):

    guest_name  = serializers.CharField(source="guest.full_name", read_only=True)
    guest_email = serializers.CharField(source="guest.email",     read_only=True)
    event_name  = serializers.CharField(source="event.name",      read_only=True)

    class Meta:
        model  = RSVP
        fields = [
            "id", "guest", "guest_name", "guest_email",
            "event", "event_name", "status", "updated_at"
        ]


# ─────────────────────────────────────────────
# RSVP SUMMARY SERIALIZER — for agent tool response
# ─────────────────────────────────────────────

class RSVPSummarySerializer(serializers.Serializer):

    event_name = serializers.CharField()
    total      = serializers.IntegerField()
    accepted   = serializers.IntegerField()
    pending    = serializers.IntegerField()
    declined   = serializers.IntegerField()