from decimal import Decimal

from django.conf import settings
from django.db import models
from django.db.models import Count, F, Q
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)

    class Meta:
        verbose_name_plural = "categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class EventQuerySet(models.QuerySet):
    def active_with_details(self):
        """Active events with category and organizer in one query,
        attendees in a second one (fixes the N+1 problem)."""
        return (
            self.filter(is_active=True)
            .select_related("category", "organizer")
            .prefetch_related("attendees")
        )

    def cheap_or_webdev(self):
        return self.filter(Q(price__lt=Decimal("50.00")) | Q(category__slug="web-dev"))

    def overbooked(self):
        return self.annotate(attendee_count=Count("attendees")).filter(
            attendee_count__gt=F("max_capacity")
        )


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    location = models.CharField(max_length=200, blank=True)
    start_date = models.DateTimeField()
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_capacity = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="events"
    )
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organized_events",
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name="registered_events",
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ["start_date"]

    def __str__(self):
        return self.title