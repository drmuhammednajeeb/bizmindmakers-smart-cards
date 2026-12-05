from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from .access import get_accessible_organizations, get_active_membership_or_404
from .models import Membership, Organization

User = get_user_model()

class OrganizationAccessTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(email="alice@example.com", password="Strong-pass-123")
        self.bob = User.objects.create_user(email="bob@example.com", password="Strong-pass-123")
        self.org_a = Organization.objects.create(name="Alpha Clinic", slug="alpha-clinic")
        self.org_b = Organization.objects.create(name="Beta Clinic", slug="beta-clinic")
        Membership.objects.create(organization=self.org_a, user=self.alice, role=Membership.Role.OWNER)
        Membership.objects.create(organization=self.org_b, user=self.bob, role=Membership.Role.OWNER)

    def test_user_sees_only_organizations_with_active_membership(self):
        self.assertEqual(list(get_accessible_organizations(user=self.alice)), [self.org_a])

    def test_cross_tenant_membership_lookup_returns_404(self):
        with self.assertRaises(Exception) as raised:
            get_active_membership_or_404(user=self.alice, organization_id=self.org_b.id)
        self.assertEqual(getattr(raised.exception, "status_code", None), 404)

    def test_inactive_membership_is_denied(self):
        Membership.objects.filter(organization=self.org_a, user=self.alice).update(is_active=False)
        with self.assertRaises(Exception) as raised:
            get_active_membership_or_404(user=self.alice, organization_id=self.org_a.id)
        self.assertEqual(getattr(raised.exception, "status_code", None), 404)

    def test_inactive_organization_is_hidden(self):
        self.org_a.is_active = False
        self.org_a.save(update_fields=["is_active"])
        self.assertEqual(list(get_accessible_organizations(user=self.alice)), [])

    def test_duplicate_membership_is_rejected(self):
        from django.db import IntegrityError, transaction
        with self.assertRaises(IntegrityError), transaction.atomic():
            Membership.objects.create(organization=self.org_a, user=self.alice, role=Membership.Role.ADMIN)


class OrganizationAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.alice = User.objects.create_user(email="alice@example.com", password="Strong-pass-123")
        self.bob = User.objects.create_user(email="bob@example.com", password="Strong-pass-123")
        self.org_a = Organization.objects.create(name="Alpha Clinic", slug="alpha-clinic")
        self.org_b = Organization.objects.create(name="Beta Clinic", slug="beta-clinic")
        Membership.objects.create(organization=self.org_a, user=self.alice, role=Membership.Role.OWNER)
        Membership.objects.create(organization=self.org_b, user=self.bob, role=Membership.Role.OWNER)

    def test_api_list_is_tenant_scoped(self):
        self.client.force_authenticate(user=self.alice)
        response = self.client.get("/api/v1/organizations/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["id"] for item in response.data], [str(self.org_a.id)])

    def test_api_blocks_cross_tenant_detail(self):
        self.client.force_authenticate(user=self.alice)
        response = self.client.get(f"/api/v1/organizations/{self.org_b.id}/")
        self.assertEqual(response.status_code, 404)

    def test_create_organization_assigns_request_user_as_owner(self):
        self.client.force_authenticate(user=self.alice)
        response = self.client.post(
            "/api/v1/organizations/",
            {"name": "Gamma Center", "slug": "gamma-center"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["role"], Membership.Role.OWNER)
        self.assertTrue(Membership.objects.filter(
            organization_id=response.data["id"],
            user=self.alice,
            role=Membership.Role.OWNER,
            is_active=True,
        ).exists())

    def test_anonymous_user_cannot_list_organizations(self):
        response = self.client.get("/api/v1/organizations/")
        self.assertEqual(response.status_code, 403)
