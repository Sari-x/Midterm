from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Category, Event

User = get_user_model()


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class OrganizerSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "first_name", "last_name"]


class EventSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), write_only=True
    )
    category_detail = CategorySerializer(source="category", read_only=True)
    organizer = OrganizerSerializer(read_only=True)
    attendee_count = serializers.SerializerMethodField()

    class Meta:
        model = Event
        fields = [
            "id", "title", "description", "location", "start_date",
            "price", "max_capacity", "is_active",
            "category", "category_detail", "organizer",
            "attendee_count", "created_at",
        ]
        read_only_fields = ["created_at"]

    def get_attendee_count(self, obj):
        return len(obj.attendees.all())  # uses the prefetched data

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_max_capacity(self, value):
        if value < 1:
            raise serializers.ValidationError("Capacity must be at least 1.")
        return value