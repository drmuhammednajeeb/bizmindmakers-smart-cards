from django.http import Http404

from .models import Membership


ROLE_LEVEL = {
    Membership.Role.VIEWER: 10,
    Membership.Role.EDITOR: 20,
    Membership.Role.ADMIN: 30,
    Membership.Role.OWNER: 40,
}


def get_membership_or_404(*, user, tenant_id, minimum_role=Membership.Role.VIEWER):
    """Return an active membership or conceal tenant access with a 404 response."""
    if not getattr(user, "is_authenticated", False):
        raise Http404

    try:
        membership = Membership.objects.select_related("tenant").get(
            user=user,
            tenant_id=tenant_id,
            is_active=True,
            tenant__is_active=True,
        )
    except Membership.DoesNotExist as exc:
        raise Http404 from exc

    if ROLE_LEVEL[membership.role] < ROLE_LEVEL[minimum_role]:
        raise Http404

    return membership
