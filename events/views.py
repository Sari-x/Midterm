from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets
from rest_framework.filters import OrderingFilter, SearchFilter
from rest_framework.permissions import IsAuthenticatedOrReadOnly

from .models import Event
from .serializers import EventSerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filterset_fields = {
        "category__slug": ["exact"],
        "price": ["exact", "lt", "gt"],
    }
    search_fields = ["title", "description", "location"]
    ordering_fields = ["price", "start_date", "title"]

    def get_queryset(self):
        if self.action == "list":
            return Event.objects.active_with_details()
        return Event.objects.select_related("category", "organizer").prefetch_related(
            "attendees"
        )

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)