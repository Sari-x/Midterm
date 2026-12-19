import os

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.db import connection
from django.test.utils import CaptureQueriesContext

from events.models import Event

print("Manager class:", type(Event.objects))

with CaptureQueriesContext(connection) as bad:
    for e in Event.objects.filter(is_active=True):
        print(e.title, e.category.name, e.organizer.email)
print("Without optimization:", len(bad), "queries")

with CaptureQueriesContext(connection) as good:
    for e in Event.objects.active_with_details():
        print(e.title, e.category.name, e.organizer.email, e.attendees.count())
print("With optimization:", len(good), "queries")

print("Price < 50 OR web-dev:", list(Event.objects.cheap_or_webdev()))
print("Overbooked:", list(Event.objects.overbooked()))