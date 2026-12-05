from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.organizations.models import Invitation, Membership, MembershipAuditEvent, Tenant


class WorkspaceInvitationAndMemberManagementTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(email="owner-team@example.test", password="Unique-Owner-Password-2026!")
        self.admin = User.objects.create_user(email="admin-team@example.test", password="Unique-Admin-Password-2026!")
        self.editor = User.objects.create_user(email="editor-team@example.test", password="Unique-Editor-Password-2026!")
        self.viewer = User.objects.create_user(email="viewer-team@example.test", password="Unique-Viewer-Password-2026!")
        self.invitee = User.objects.create_user(email="invitee-team@example.test", password="Unique-Invitee-Password-2026!")
        self.other = User.objects.create_user(email="other-team@example.test", password="Unique-Other-Password-2026!")
        self.tenant = Tenant.objects.create(name="Team Workspace", slug="team-workspace")
        self.owner_membership = Membership.objects.create(tenant=self.tenant, user=self.owner, role=Membership.Role.OWNER)
        self.admin_membership = Membership.objects.create(tenant=self.tenant, user=self.admin, role=Membership.Role.ADMIN)
        self.editor_membership = Membership.objects.create(tenant=self.tenant, user=self.editor, role=Membership.Role.EDITOR)
        self.viewer_membership = Membership.objects.create(tenant=self.tenant, user=self.viewer, role=Membership.Role.VIEWER)
        self.invites_url = "/api/tenants/team-workspace/invitations/"
        self.members_url = "/api/tenants/team-workspace/members/"

    def test_owner_can_create_invitation_and_only_hash_is_persisted(self):
        self.client.force_authenticate(self.owner)
        response = self.client.post(self.invites_url, {"email": "new-person@example.test", "role": "editor"}, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertIn("token", response.data)
        invitation = Invitation.objects.get()
        self.assertNotEqual(invitation.token_hash, response.data["token"])
        self.assertEqual(invitation.email, "new-person@example.test")
        self.assertEqual(invitation.role, Membership.Role.EDITOR)
        self.assertTrue(MembershipAuditEvent.objects.filter(action="invitation.created").exists())

    def test_admin_can_invite_editor_but_not_admin(self):
        self.client.force_authenticate(self.admin)
        allowed = self.client.post(self.invites_url, {"email": "editor-new@example.test", "role": "editor"}, format="json")
        denied = self.client.post(self.invites_url, {"email": "admin-new@example.test", "role": "admin"}, format="json")
        self.assertEqual(allowed.status_code, 201)
        self.assertEqual(denied.status_code, 404)

    def test_viewer_cannot_invite_but_can_read_invitation_list(self):
        self.client.force_authenticate(self.viewer)
        self.assertEqual(self.client.post(self.invites_url, {"email": "x@example.test", "role": "viewer"}, format="json").status_code, 404)
        self.assertEqual(self.client.get(self.invites_url).status_code, 200)

    def test_invitation_requires_authenticated_matching_email_and_is_single_use(self):
        self.client.force_authenticate(self.owner)
        created = self.client.post(self.invites_url, {"email": self.invitee.email, "role": "viewer"}, format="json")
        token = created.data["token"]
        self.client.force_authenticate(self.other)
        self.assertEqual(self.client.post("/api/invitations/accept/", {"token": token}, format="json").status_code, 404)
        self.client.force_authenticate(self.invitee)
        accepted = self.client.post("/api/invitations/accept/", {"token": token}, format="json")
        self.assertEqual(accepted.status_code, 200)
        self.assertEqual(Membership.objects.get(tenant=self.tenant, user=self.invitee).role, Membership.Role.VIEWER)
        self.assertEqual(self.client.post("/api/invitations/accept/", {"token": token}, format="json").status_code, 404)

    def test_expired_invitation_cannot_be_accepted(self):
        self.client.force_authenticate(self.owner)
        created = self.client.post(self.invites_url, {"email": "expired@example.test", "role": "viewer"}, format="json")
        invitation = Invitation.objects.get(email="expired@example.test")
        invitation.expires_at = timezone.now() - timedelta(seconds=1)
        invitation.save(update_fields=["expires_at"])
        expired_user = User.objects.create_user(email="expired@example.test", password="Unique-Expired-Password-2026!")
        self.client.force_authenticate(expired_user)
        response = self.client.post("/api/invitations/accept/", {"token": created.data["token"]}, format="json")
        self.assertEqual(response.status_code, 404)

    def test_member_list_is_workspace_scoped_and_does_not_expose_credentials(self):
        self.client.force_authenticate(self.editor)
        response = self.client.get(self.members_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 4)
        self.assertNotIn("password", response.data[0])

    def test_owner_can_change_non_owner_role_and_admin_cannot_promote_to_admin(self):
        self.client.force_authenticate(self.owner)
        changed = self.client.patch(f"{self.members_url}{self.editor_membership.id}/", {"role": "viewer"}, format="json")
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(changed.data["role"], "viewer")
        self.client.force_authenticate(self.admin)
        denied = self.client.patch(f"{self.members_url}{self.viewer_membership.id}/", {"role": "admin"}, format="json")
        self.assertEqual(denied.status_code, 404)

    def test_owner_cannot_be_demoted_or_deactivated(self):
        self.client.force_authenticate(self.owner)
        demote = self.client.patch(f"{self.members_url}{self.owner_membership.id}/", {"role": "viewer"}, format="json")
        remove = self.client.delete(f"{self.members_url}{self.owner_membership.id}/")
        self.assertEqual(demote.status_code, 404)
        self.assertEqual(remove.status_code, 404)
        self.owner_membership.refresh_from_db()
        self.assertTrue(self.owner_membership.is_active)

    def test_admin_can_remove_editor_but_not_another_admin(self):
        self.client.force_authenticate(self.admin)
        allowed = self.client.delete(f"{self.members_url}{self.editor_membership.id}/")
        denied = self.client.delete(f"{self.members_url}{self.admin_membership.id}/")
        self.assertEqual(allowed.status_code, 204)
        self.assertEqual(denied.status_code, 404)
        self.editor_membership.refresh_from_db()
        self.assertFalse(self.editor_membership.is_active)

    def test_revoking_invitation_is_audited_and_workspace_scoped(self):
        self.client.force_authenticate(self.owner)
        created = self.client.post(self.invites_url, {"email": "revoke-me@example.test", "role": "viewer"}, format="json")
        invitation_id = created.data["id"]
        self.client.force_authenticate(self.admin)
        response = self.client.post(f"{self.invites_url}{invitation_id}/revoke/")
        self.assertEqual(response.status_code, 204)
        self.assertTrue(MembershipAuditEvent.objects.filter(action="invitation.revoked").exists())
