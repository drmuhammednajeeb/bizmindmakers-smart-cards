from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.organizations.models import Membership, Tenant


class TenantWorkspaceAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(email="owner-api@example.test", password="Unique-Owner-Password-2026!")
        self.viewer = User.objects.create_user(email="viewer-api@example.test", password="Unique-Viewer-Password-2026!")
        self.outsider = User.objects.create_user(email="outsider-api@example.test", password="Unique-Outsider-Password-2026!")
        self.tenant = Tenant.objects.create(name="API Workspace", slug="api-workspace")
        Membership.objects.create(tenant=self.tenant, user=self.owner, role=Membership.Role.OWNER)
        Membership.objects.create(tenant=self.tenant, user=self.viewer, role=Membership.Role.VIEWER)

    def test_member_can_read_workspace_and_role(self):
        self.client.force_authenticate(self.viewer)
        response = self.client.get("/api/tenants/api-workspace/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["membership"]["role"], Membership.Role.VIEWER)
        self.assertEqual(response.data["slug"], self.tenant.slug)

    def test_non_member_receives_not_found(self):
        self.client.force_authenticate(self.outsider)
        response = self.client.get("/api/tenants/api-workspace/")
        self.assertEqual(response.status_code, 404)

    def test_anonymous_user_cannot_read_workspace(self):
        response = self.client.get("/api/tenants/api-workspace/")
        self.assertIn(response.status_code, (401, 403))

    def test_inactive_membership_is_denied(self):
        membership = Membership.objects.get(tenant=self.tenant, user=self.viewer)
        membership.is_active = False
        membership.save(update_fields=["is_active"])
        self.client.force_authenticate(self.viewer)
        response = self.client.get("/api/tenants/api-workspace/")
        self.assertEqual(response.status_code, 404)
