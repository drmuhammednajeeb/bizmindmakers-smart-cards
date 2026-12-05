from urllib.parse import parse_qs, urlparse
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import mail
from django.http import Http404
from django.db import close_old_connections
from django.test import TestCase, TransactionTestCase, override_settings, skipUnlessDBFeature
from django.utils import timezone
from rest_framework.test import APIClient

from .access import get_accessible_organizations, get_active_membership_or_404
from .models import Membership, MembershipInvitation, Organization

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



from .models import MembershipInvitation


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    AUTH_FRONTEND_URL="https://cards.example.test",
)
class OrganizationInvitationTests(TestCase):
    def setUp(self):
        mail.outbox.clear()
        self.client = APIClient()
        self.owner = User.objects.create_user(
            email="invite-owner@example.com", password="Strong-pass-123",
            email_verified_at=timezone.now(),
        )
        self.admin = User.objects.create_user(email="invite-admin@example.com", password="Strong-pass-123")
        self.viewer = User.objects.create_user(email="invite-viewer@example.com", password="Strong-pass-123")
        self.invitee = User.objects.create_user(
            email="new-invitee@example.com", password="Strong-pass-123",
            email_verified_at=timezone.now(),
        )
        self.unverified = User.objects.create_user(email="unverified-invitee@example.com", password="Strong-pass-123")
        self.organization = Organization.objects.create(name="Invitation Clinic", slug="invitation-clinic")
        self.owner_membership = Membership.objects.create(
            organization=self.organization, user=self.owner, role=Membership.Role.OWNER
        )
        self.admin_membership = Membership.objects.create(
            organization=self.organization, user=self.admin, role=Membership.Role.ADMIN
        )
        self.viewer_membership = Membership.objects.create(
            organization=self.organization, user=self.viewer, role=Membership.Role.VIEWER
        )
        self.invites_url = f"/api/v1/organizations/{self.organization.id}/invitations/"

    def invite_as(self, user, email="new-invitee@example.com", role="EDITOR"):
        self.client.force_authenticate(user)
        return self.client.post(self.invites_url, {"email": email, "role": role}, format="json")

    def get_token(self):
        link = next(
            part for part in mail.outbox[0].body.split()
            if part.startswith("https://cards.example.test/dashboard/?flow=accept-invitation&")
        )
        return parse_qs(urlparse(link).query)["token"][0]

    def test_owner_can_invite_and_token_is_hashed_at_rest(self):
        response = self.invite_as(self.owner)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(mail.outbox), 1)
        token = self.get_token()
        invitation = MembershipInvitation.objects.get(id=response.data["id"])
        self.assertNotEqual(invitation.token_hash, token)
        self.assertEqual(invitation.email, "new-invitee@example.com")
        self.assertEqual(invitation.role, Membership.Role.EDITOR)

    def test_admin_can_invite_editor_but_not_admin(self):
        denied = self.invite_as(self.admin, email="admin-target@example.com", role=Membership.Role.ADMIN)
        self.assertEqual(denied.status_code, 403)
        allowed = self.invite_as(self.admin, email="editor-target@example.com", role=Membership.Role.EDITOR)
        self.assertEqual(allowed.status_code, 201)

    def test_invited_verified_user_can_accept_and_become_member(self):
        created = self.invite_as(self.owner)
        self.assertEqual(created.status_code, 201)
        token = self.get_token()
        self.client.force_authenticate(self.invitee)
        accepted = self.client.post(
            "/api/v1/organizations/invitations/accept/",
            {"token": token},
            format="json",
        )
        self.assertEqual(accepted.status_code, 200)
        self.assertEqual(accepted.data["role"], Membership.Role.EDITOR)
        membership = Membership.objects.get(organization=self.organization, user=self.invitee)
        self.assertTrue(membership.is_active)
        invitation = MembershipInvitation.objects.get(id=created.data["id"])
        self.assertIsNotNone(invitation.accepted_at)

    def test_invitation_requires_matching_verified_email(self):
        self.invite_as(self.owner)
        token = self.get_token()
        self.client.force_authenticate(self.unverified)
        self.assertEqual(
            self.client.post("/api/v1/organizations/invitations/accept/", {"token": token}, format="json").status_code,
            403,
        )
        self.client.force_authenticate(self.viewer)
        self.assertEqual(
            self.client.post("/api/v1/organizations/invitations/accept/", {"token": token}, format="json").status_code,
            403,
        )

    def test_expired_or_revoked_invitation_cannot_be_accepted(self):
        created = self.invite_as(self.owner)
        token = self.get_token()
        invitation = MembershipInvitation.objects.get(id=created.data["id"])
        invitation.expires_at = timezone.now() - timezone.timedelta(days=1)
        invitation.save(update_fields=["expires_at"])
        self.client.force_authenticate(self.invitee)
        expired = self.client.post("/api/v1/organizations/invitations/accept/", {"token": token}, format="json")
        self.assertEqual(expired.status_code, 400)

    def test_owner_can_list_and_revoke_pending_invitation(self):
        created = self.invite_as(self.owner)
        self.client.force_authenticate(self.owner)
        listing = self.client.get(self.invites_url)
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(len(listing.data), 1)
        revoked = self.client.delete(f"{self.invites_url}{created.data['id']}/")
        self.assertEqual(revoked.status_code, 204)
        invitation = MembershipInvitation.objects.get(id=created.data["id"])
        self.assertIsNotNone(invitation.revoked_at)

    def test_viewer_cannot_list_or_create_invitations(self):
        self.client.force_authenticate(self.viewer)
        self.assertEqual(self.client.get(self.invites_url).status_code, 404)
        denied = self.client.post(
            self.invites_url,
            {"email": "another@example.com", "role": Membership.Role.VIEWER},
            format="json",
        )
        self.assertEqual(denied.status_code, 404)

    def test_active_member_cannot_be_invited_again(self):
        response = self.invite_as(self.owner, email="invite-admin@example.com")
        self.assertEqual(response.status_code, 400)

    def test_duplicate_pending_invitation_returns_conflict(self):
        first = self.invite_as(self.owner, email="duplicate-invite@example.com")
        second = self.invite_as(self.owner, email="duplicate-invite@example.com")
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 409)
        self.assertEqual(
            MembershipInvitation.objects.filter(
                organization=self.organization,
                email="duplicate-invite@example.com",
                accepted_at__isnull=True,
                revoked_at__isnull=True,
            ).count(),
            1,
        )
        self.assertEqual(len(mail.outbox), 1)

    def test_invitation_is_removed_when_email_delivery_fails(self):
        with patch("apps.organizations.views.send_mail", side_effect=RuntimeError("SMTP unavailable")):
            response = self.invite_as(
                self.owner, email="delivery-failure@example.com"
            )
        self.assertEqual(response.status_code, 503)
        self.assertFalse(
            MembershipInvitation.objects.filter(
                organization=self.organization,
                email="delivery-failure@example.com",
            ).exists()
        )

    def test_admin_cannot_revoke_an_administrator_invitation(self):
        created = self.invite_as(
            self.owner, email="future-admin@example.com", role=Membership.Role.ADMIN
        )
        self.assertEqual(created.status_code, 201)
        self.client.force_authenticate(self.admin)
        response = self.client.delete(f"{self.invites_url}{created.data['id']}/")
        self.assertEqual(response.status_code, 403)
        invitation = MembershipInvitation.objects.get(id=created.data["id"])
        self.assertIsNone(invitation.revoked_at)

    def test_invalid_invitation_token_is_rejected(self):
        self.client.force_authenticate(self.invitee)
        response = self.client.post(
            "/api/v1/organizations/invitations/accept/",
            {"token": "x" * 32},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_active_member_cannot_accept_an_invitation(self):
        import hashlib
        from datetime import timedelta

        Membership.objects.create(
            organization=self.organization,
            user=self.invitee,
            role=Membership.Role.VIEWER,
            is_active=True,
        )
        raw_token = "active-member-invitation-token-12345"
        invitation = MembershipInvitation.objects.create(
            organization=self.organization,
            email=self.invitee.email,
            role=Membership.Role.EDITOR,
            token_hash=hashlib.sha256(raw_token.encode("utf-8")).hexdigest(),
            invited_by=self.owner,
            expires_at=timezone.now() + timedelta(days=1),
        )
        self.client.force_authenticate(self.invitee)
        response = self.client.post(
            "/api/v1/organizations/invitations/accept/",
            {"token": raw_token},
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        invitation.refresh_from_db()
        self.assertIsNone(invitation.accepted_at)

    def test_invitation_reactivates_an_inactive_membership_with_invited_role(self):
        import hashlib
        from datetime import timedelta

        membership = Membership.objects.create(
            organization=self.organization,
            user=self.invitee,
            role=Membership.Role.VIEWER,
            is_active=False,
        )
        raw_token = "reactivate-member-invitation-token-123"
        invitation = MembershipInvitation.objects.create(
            organization=self.organization,
            email=self.invitee.email,
            role=Membership.Role.EDITOR,
            token_hash=hashlib.sha256(raw_token.encode("utf-8")).hexdigest(),
            invited_by=self.owner,
            expires_at=timezone.now() + timedelta(days=1),
        )
        self.client.force_authenticate(self.invitee)
        response = self.client.post(
            "/api/v1/organizations/invitations/accept/",
            {"token": raw_token},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        membership.refresh_from_db()
        invitation.refresh_from_db()
        self.assertTrue(membership.is_active)
        self.assertEqual(membership.role, Membership.Role.EDITOR)
        self.assertIsNotNone(invitation.accepted_at)



class OrganizationProfileUpdateTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(email="profile-owner@example.com", password="Strong-pass-123")
        self.admin = User.objects.create_user(email="profile-admin@example.com", password="Strong-pass-123")
        self.viewer = User.objects.create_user(email="profile-viewer@example.com", password="Strong-pass-123")
        self.organization = Organization.objects.create(name="Original Clinic", slug="original-clinic")
        Membership.objects.create(organization=self.organization, user=self.owner, role=Membership.Role.OWNER)
        Membership.objects.create(organization=self.organization, user=self.admin, role=Membership.Role.ADMIN)
        Membership.objects.create(organization=self.organization, user=self.viewer, role=Membership.Role.VIEWER)
        self.url = f"/api/v1/organizations/{self.organization.id}/"

    def test_owner_can_update_organization_display_name(self):
        self.client.force_authenticate(self.owner)
        response = self.client.patch(self.url, {"name": "Updated Medical Center"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Updated Medical Center")
        self.assertEqual(Organization.objects.get(pk=self.organization.pk).name, "Updated Medical Center")

    def test_admin_and_viewer_cannot_update_organization_name(self):
        self.client.force_authenticate(self.admin)
        self.assertEqual(
            self.client.patch(self.url, {"name": "Admin Attempt"}, format="json").status_code,
            404,
        )
        self.client.force_authenticate(self.viewer)
        self.assertEqual(
            self.client.patch(self.url, {"name": "Viewer Attempt"}, format="json").status_code,
            404,
        )
        self.assertEqual(Organization.objects.get(pk=self.organization.pk).name, "Original Clinic")

    def test_cross_tenant_update_is_hidden(self):
        other = Organization.objects.create(name="Other Clinic", slug="other-clinic")
        self.client.force_authenticate(self.owner)
        response = self.client.patch(f"/api/v1/organizations/{other.id}/", {"name": "Attempt"}, format="json")
        self.assertEqual(response.status_code, 404)

    def test_blank_organization_name_is_rejected(self):
        self.client.force_authenticate(self.owner)
        response = self.client.patch(self.url, {"name": "   "}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Organization.objects.get(pk=self.organization.pk).name, "Original Clinic")



class OperationalAdminReadOnlyTests(TestCase):
    def setUp(self):
        from django.contrib.admin.sites import AdminSite
        from django.test import RequestFactory
        from apps.cards.admin import CardAdmin, CardDailyMetricAdmin, CardLinkAdmin, CardThemeAdmin
        from apps.cards.models import Card, CardDailyMetric, CardLink, CardTheme
        from .admin import MembershipAdmin, MembershipInvitationAdmin, OrganizationAdmin, MembershipInline
        from .models import MembershipInvitation

        self.site = AdminSite()
        self.request = RequestFactory().get("/admin/")
        self.request.user = User.objects.create_superuser(email="admin-readonly-tests@example.com", password="Strong-pass-123")
        self.admin_classes = [
            (OrganizationAdmin, Organization),
            (MembershipAdmin, Membership),
            (MembershipInvitationAdmin, MembershipInvitation),
            (CardAdmin, Card),
            (CardLinkAdmin, CardLink),
            (CardThemeAdmin, CardTheme),
            (CardDailyMetricAdmin, CardDailyMetric),
        ]

    def test_operational_models_cannot_be_created_or_deleted_in_django_admin(self):
        for admin_class, model in self.admin_classes:
            with self.subTest(model=model.__name__):
                model_admin = admin_class(model, self.site)
                self.assertFalse(model_admin.has_add_permission(self.request))
                self.assertFalse(model_admin.has_delete_permission(self.request))

    def test_membership_inline_is_read_only(self):
        from apps.organizations.admin import MembershipInline
        inline = MembershipInline(Organization, self.site)
        self.assertFalse(inline.has_add_permission(self.request, None))
        self.assertFalse(inline.has_delete_permission(self.request, None))
        self.assertEqual(set(inline.readonly_fields), {"user", "role", "is_active", "created_at"})


class ConcurrentOrganizationOwnerInvariantTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        self.organization = Organization.objects.create(
            name="Concurrent Owners Clinic",
            slug="concurrent-owners-clinic",
        )
        self.owner_a = User.objects.create_user(
            email="concurrent-owner-a@example.com", password="Strong-pass-123"
        )
        self.owner_b = User.objects.create_user(
            email="concurrent-owner-b@example.com", password="Strong-pass-123"
        )
        Membership.objects.create(
            organization=self.organization, user=self.owner_a, role=Membership.Role.OWNER
        )
        Membership.objects.create(
            organization=self.organization, user=self.owner_b, role=Membership.Role.OWNER
        )
        self.members_url = f"/api/v1/organizations/{self.organization.id}/members/"

    @skipUnlessDBFeature("has_select_for_update")
    def test_concurrent_owner_demotion_cannot_remove_both_owners(self):
        barrier = Barrier(2)

        def demote(actor_id, target_id):
            close_old_connections()
            try:
                actor = User.objects.get(pk=actor_id)
                client = APIClient()
                client.force_authenticate(user=actor)
                barrier.wait(timeout=10)
                response = client.patch(
                    f"{self.members_url}{target_id}/",
                    {"role": Membership.Role.VIEWER},
                    format="json",
                )
                return response.status_code
            finally:
                close_old_connections()

        target_b = Membership.objects.get(
            organization=self.organization, user=self.owner_b
        ).pk
        target_a = Membership.objects.get(
            organization=self.organization, user=self.owner_a
        ).pk
        with ThreadPoolExecutor(max_workers=2) as pool:
            first = pool.submit(demote, self.owner_a.pk, target_b)
            second = pool.submit(demote, self.owner_b.pk, target_a)
            statuses = [first.result(timeout=30), second.result(timeout=30)]

        self.assertEqual(statuses.count(200), 1, statuses)
        self.assertEqual(
            Membership.objects.filter(
                organization=self.organization,
                role=Membership.Role.OWNER,
                is_active=True,
            ).count(),
            1,
        )
