from django.contrib.auth import get_user_model
from django.http import Http404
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
        with self.assertRaises(Http404):
            get_active_membership_or_404(user=self.alice, organization_id=self.org_b.id)

    def test_inactive_membership_is_denied(self):
        Membership.objects.filter(organization=self.org_a, user=self.alice).update(is_active=False)
        with self.assertRaises(Http404):
            get_active_membership_or_404(user=self.alice, organization_id=self.org_a.id)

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


class OrganizationMemberManagementTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(email="owner@example.com", password="Strong-pass-123")
        self.admin = User.objects.create_user(email="admin@example.com", password="Strong-pass-123")
        self.editor = User.objects.create_user(email="editor@example.com", password="Strong-pass-123")
        self.viewer = User.objects.create_user(email="viewer@example.com", password="Strong-pass-123")
        self.other_owner = User.objects.create_user(email="other-owner@example.com", password="Strong-pass-123")
        self.organization = Organization.objects.create(name="Members Clinic", slug="members-clinic")
        self.owner_membership = Membership.objects.create(
            organization=self.organization, user=self.owner, role=Membership.Role.OWNER
        )
        self.admin_membership = Membership.objects.create(
            organization=self.organization, user=self.admin, role=Membership.Role.ADMIN
        )
        self.editor_membership = Membership.objects.create(
            organization=self.organization, user=self.editor, role=Membership.Role.EDITOR
        )
        self.viewer_membership = Membership.objects.create(
            organization=self.organization, user=self.viewer, role=Membership.Role.VIEWER
        )
        self.other_owner_membership = Membership.objects.create(
            organization=self.organization, user=self.other_owner, role=Membership.Role.OWNER
        )
        self.members_url = f"/api/v1/organizations/{self.organization.id}/members/"

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def test_member_list_is_scoped_to_current_organization(self):
        self.authenticate(self.owner)
        response = self.client.get(self.members_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 5)
        self.assertEqual(
            {row["email"] for row in response.data},
            {
                "owner@example.com",
                "admin@example.com",
                "editor@example.com",
                "viewer@example.com",
                "other-owner@example.com",
            },
        )

    def test_editor_cannot_view_member_directory(self):
        self.authenticate(self.editor)
        response = self.client.get(self.members_url)
        self.assertEqual(response.status_code, 404)

    def test_owner_can_change_another_members_role(self):
        self.authenticate(self.owner)
        response = self.client.patch(
            f"{self.members_url}{self.editor_membership.id}/",
            {"role": Membership.Role.VIEWER},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.editor_membership.refresh_from_db()
        self.assertEqual(self.editor_membership.role, Membership.Role.VIEWER)

    def test_admin_cannot_promote_member_to_owner_or_admin(self):
        self.authenticate(self.admin)
        response = self.client.patch(
            f"{self.members_url}{self.editor_membership.id}/",
            {"role": Membership.Role.OWNER},
            format="json",
        )
        self.assertEqual(response.status_code, 403)
        self.editor_membership.refresh_from_db()
        self.assertEqual(self.editor_membership.role, Membership.Role.EDITOR)

    def test_admin_cannot_modify_owner_or_admin(self):
        self.authenticate(self.admin)
        response = self.client.patch(
            f"{self.members_url}{self.owner_membership.id}/",
            {"role": Membership.Role.VIEWER},
            format="json",
        )
        self.assertEqual(response.status_code, 403)

    def test_admin_can_manage_editor_and_viewer_members(self):
        self.authenticate(self.admin)
        response = self.client.patch(
            f"{self.members_url}{self.viewer_membership.id}/",
            {"role": Membership.Role.EDITOR},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.viewer_membership.refresh_from_db()
        self.assertEqual(self.viewer_membership.role, Membership.Role.EDITOR)

    def test_owner_can_deactivate_another_membership(self):
        self.authenticate(self.owner)
        response = self.client.delete(f"{self.members_url}{self.editor_membership.id}/")
        self.assertEqual(response.status_code, 204)
        self.editor_membership.refresh_from_db()
        self.assertFalse(self.editor_membership.is_active)

    def test_member_cannot_change_own_role_or_remove_self(self):
        self.authenticate(self.owner)
        patch_response = self.client.patch(
            f"{self.members_url}{self.owner_membership.id}/",
            {"role": Membership.Role.ADMIN},
            format="json",
        )
        delete_response = self.client.delete(f"{self.members_url}{self.owner_membership.id}/")
        self.assertEqual(patch_response.status_code, 403)
        self.assertEqual(delete_response.status_code, 403)

    def test_editor_cannot_manage_members(self):
        self.authenticate(self.editor)
        response = self.client.patch(
            f"{self.members_url}{self.viewer_membership.id}/",
            {"role": Membership.Role.EDITOR},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_cross_tenant_member_id_is_not_exposed(self):
        self.authenticate(self.owner)
        foreign_membership = Membership.objects.create(
            organization=Organization.objects.create(name="Foreign Clinic", slug="foreign-clinic"),
            user=User.objects.create_user(email="foreign@example.com", password="Strong-pass-123"),
            role=Membership.Role.EDITOR,
        )
        response = self.client.patch(
            f"{self.members_url}{foreign_membership.id}/",
            {"role": Membership.Role.VIEWER},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_inactive_membership_cannot_be_modified(self):
        self.editor_membership.is_active = False
        self.editor_membership.save(update_fields=["is_active"])
        self.authenticate(self.owner)
        response = self.client.patch(
            f"{self.members_url}{self.editor_membership.id}/",
            {"role": Membership.Role.VIEWER},
            format="json",
        )
        self.assertEqual(response.status_code, 404)


from apps.platform.models import AuditLog


class OrganizationAuditTrailTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(email="audit-owner@example.com", password="Strong-pass-123")
        self.editor = User.objects.create_user(email="audit-editor@example.com", password="Strong-pass-123")
        self.organization = Organization.objects.create(name="Audit Members", slug="audit-members")
        self.owner_membership = Membership.objects.create(
            organization=self.organization, user=self.owner, role=Membership.Role.OWNER
        )
        self.editor_membership = Membership.objects.create(
            organization=self.organization, user=self.editor, role=Membership.Role.EDITOR
        )

    def test_organization_creation_writes_audit_event(self):
        self.client.force_authenticate(self.owner)
        response = self.client.post(
            "/api/v1/organizations/",
            {"name": "New Audited Org", "slug": "new-audited-org"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(AuditLog.objects.filter(
            action="organization.created", target_id=response.data["id"]
        ).exists())

    def test_membership_role_change_and_deactivation_are_audited(self):
        self.client.force_authenticate(self.owner)
        url = f"/api/v1/organizations/{self.organization.id}/members/{self.editor_membership.id}/"
        changed = self.client.patch(url, {"role": Membership.Role.VIEWER}, format="json")
        self.assertEqual(changed.status_code, 200)
        event = AuditLog.objects.get(action="membership.role_changed", target_id=str(self.editor_membership.id))
        self.assertEqual(event.metadata, {"from_role": "EDITOR", "to_role": "VIEWER"})
        removed = self.client.delete(url)
        self.assertEqual(removed.status_code, 204)
        self.assertTrue(AuditLog.objects.filter(action="membership.disabled", target_id=str(self.editor_membership.id)).exists())
