from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.cards.models import Card
from apps.organizations.models import Membership, Tenant


class TenantCardAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(email="card-owner@example.test", password="Unique-Owner-Password-2026!")
        self.editor = User.objects.create_user(email="card-editor@example.test", password="Unique-Editor-Password-2026!")
        self.viewer = User.objects.create_user(email="card-viewer@example.test", password="Unique-Viewer-Password-2026!")
        self.tenant = Tenant.objects.create(name="Cards Workspace", slug="cards-workspace")
        self.other_tenant = Tenant.objects.create(name="Other Workspace", slug="other-workspace")
        Membership.objects.create(tenant=self.tenant, user=self.owner, role=Membership.Role.OWNER)
        Membership.objects.create(tenant=self.tenant, user=self.editor, role=Membership.Role.EDITOR)
        Membership.objects.create(tenant=self.tenant, user=self.viewer, role=Membership.Role.VIEWER)
        self.card = Card.objects.create(
            tenant=self.tenant, slug="workspace-card", display_name="Workspace Card"
        )
        self.foreign_card = Card.objects.create(
            tenant=self.other_tenant, slug="foreign-card", display_name="Foreign Card"
        )
        self.list_url = "/api/tenants/cards-workspace/cards/"

    def test_viewer_can_list_but_cannot_create_cards(self):
        self.client.force_authenticate(self.viewer)
        listed = self.client.get(self.list_url)
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.data), 1)
        created = self.client.post(
            self.list_url, {"slug": "viewer-card", "display_name": "Viewer Card"}, format="json"
        )
        self.assertEqual(created.status_code, 404)
        self.assertFalse(Card.objects.filter(slug="viewer-card").exists())

    def test_editor_can_create_and_update_card(self):
        self.client.force_authenticate(self.editor)
        created = self.client.post(
            self.list_url, {"slug": "editor-card", "display_name": "Editor Card"}, format="json"
        )
        self.assertEqual(created.status_code, 201)
        self.assertEqual(created.data["slug"], "editor-card")
        card_id = created.data["id"]
        updated = self.client.patch(
            f"{self.list_url}{card_id}/", {"display_name": "Updated Card"}, format="json"
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["display_name"], "Updated Card")

    def test_editor_cannot_delete_card(self):
        self.client.force_authenticate(self.editor)
        response = self.client.delete(f"{self.list_url}{self.card.id}/")
        self.assertEqual(response.status_code, 404)
        self.assertTrue(Card.objects.filter(pk=self.card.id).exists())

    def test_owner_can_delete_card(self):
        self.client.force_authenticate(self.owner)
        response = self.client.delete(f"{self.list_url}{self.card.id}/")
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Card.objects.filter(pk=self.card.id).exists())

    def test_card_from_another_tenant_is_not_disclosed(self):
        self.client.force_authenticate(self.owner)
        response = self.client.get(f"{self.list_url}{self.foreign_card.id}/")
        self.assertEqual(response.status_code, 404)

    def test_client_cannot_assign_card_to_another_tenant(self):
        self.client.force_authenticate(self.editor)
        response = self.client.post(
            self.list_url,
            {
                "slug": "spoofed-card",
                "display_name": "Spoofed Card",
                "tenant": self.other_tenant.id,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        created = Card.objects.get(pk=response.data["id"])
        self.assertEqual(created.tenant_id, self.tenant.id)
