from django.shortcuts import get_object_or_404
from .models import Membership, Organization

def get_active_membership_or_404(*, user, organization_id, roles=None):
    """Resolve access exclusively from the authenticated user and database membership."""
    queryset = Membership.objects.select_related("organization", "user").filter(
        user=user,
        organization_id=organization_id,
        is_active=True,
        organization__is_active=True,
    )
    if roles is not None:
        queryset = queryset.filter(role__in=roles)
    return get_object_or_404(queryset)


def get_accessible_organizations(*, user):
    """Return active organizations for which this user has an active membership."""
    return Organization.objects.filter(
        is_active=True,
        memberships__user=user,
        memberships__is_active=True,
    ).distinct()
