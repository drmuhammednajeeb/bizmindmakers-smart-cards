from django.test import TestCase
from django.http import Http404

from apps.accounts.models import User
from apps.organizations.access import get_membership_or_404
from apps.organizations.models import Membership, Tenant


class TenantAccessTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="member@example.test", password="test-password-123")
        self.other_user = User.objects.create_user(email="other@example.test", password="test-password-123")
        self.tenant = Tenant.objects.create(name="Workspace A", slug="workspace-a")
        Membership.objects.create(tenant=self.tenant, user=self.user, role=Membership.Role.EDITOR)

    def test_member_can_access_own_tenant(self):
        membership = get_membership_or_404(user=self.user, tenant_id=self.tenant.id)
        self.assertEqual(membership.tenant_id, self.tenant.id)

    def test_non_member_cannot_access_tenant(self):
        with self.assertRaises(Http404):
            get_membership_or_404(user=self.other_user, tenant_id=self.tenant.id)

    def test_editor_cannot_meet_admin_threshold(self):
        with self.assertRaises(Http404):
            get_membership_or_404(
                user=self.user,
                tenant_id=self.tenant.id,
                minimum_role=Membership.Role.ADMIN,
            )

    def test_inactive_tenant_is_not_accessible(self):
        self.tenant.is_active = False
        self.tenant.save(update_fields=["is_active"])
        with self.assertRaises(Http404):
            get_membership_or_404(user=self.user, tenant_id=self.tenant.id)
