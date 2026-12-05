from rest_framework.permissions import BasePermission

from .access import get_membership_or_404
from .models import Membership


class TenantMembershipPermission(BasePermission):
    minimum_role = Membership.Role.VIEWER

    def has_permission(self, request, view):
        tenant_slug = view.kwargs.get("tenant_slug")
        if not tenant_slug or not request.user.is_authenticated:
            return False
        from .models import Tenant
        tenant = Tenant.objects.filter(slug=tenant_slug).only("id").first()
        if tenant is None:
            return False
        view.tenant_membership = get_membership_or_404(
            user=request.user, tenant_id=tenant.id, minimum_role=self.minimum_role,
        )
        return True


class TenantEditorPermission(TenantMembershipPermission):
    minimum_role = Membership.Role.EDITOR


class TenantAdminPermission(TenantMembershipPermission):
    minimum_role = Membership.Role.ADMIN


class TenantOwnerPermission(TenantMembershipPermission):
    minimum_role = Membership.Role.OWNER
