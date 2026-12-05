from django.shortcuts import get_object_or_404

from .models import Card


def get_public_card_or_404(slug):
    """Resolve only published cards belonging to an active tenant."""
    return get_object_or_404(
        Card.objects.select_related("tenant"),
        slug=slug,
        status=Card.Status.PUBLISHED,
        tenant__is_active=True,
    )
