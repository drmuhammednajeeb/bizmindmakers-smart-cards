from django.db.models import Prefetch
from django.shortcuts import get_object_or_404

from .models import Card, CardLink


def get_public_card_or_404(slug):
    """Resolve only published cards in active tenants and preload visible links only."""
    return get_object_or_404(
        Card.objects.select_related("tenant").prefetch_related(
            Prefetch(
                "links",
                queryset=CardLink.objects.filter(is_visible=True).order_by("sort_order", "id"),
            )
        ),
        slug=slug,
        status=Card.Status.PUBLISHED,
        tenant__is_active=True,
    )
