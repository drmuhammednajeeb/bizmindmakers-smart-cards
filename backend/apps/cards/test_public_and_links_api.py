from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.cards.models import Card, CardLink
from apps.organizations.models import Membership, Tenant


class CardLinkManagementApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(email="card-owner@example.test", password="Unique-Owner-Password-2026!")
        self.editor = User.objects.create_user(email="card-editor@example.test", password="Unique-Editor-Password-2026!")
        self.viewer = User.objects.create_user(email="card-viewer@example.test", password="Unique-Viewer-Password-2026!")
        self.other_owner = User.objects.create_user(email="other-owner@example.test", password="Unique-Other-Password-2026!")
        self.tenant = Tenant.objects.create(name="Card Workspace", slug="card-workspace")
        self.other_tenant = Tenant.objects.create(name="Other Workspace", slug="other-workspace")
        Membership.objects.create(tenant=self.tenant, user=self.owner, role=Membership.Role.OWNER)
        Membership.objects.create(tenant=self.tenant, user=self.editor, role=Membership.Role.EDITOR)
        Membership.objects.create(tenant=self.tenant, user=self.viewer, role=Membership.Role.VIEWER)
        Membership.objects.create(tenant=self.other_tenant, user=self.other_owner, role=Membership.Role.OWNER)
        self.card = Card.objects.create(
            tenant=self.tenant, slug="sample-profile", display_name="Sample Profile",
            status=Card.Status.PUBLISHED,
        )
        self.other_card = Card.objects.create(
            tenant=self.other_tenant, slug="other-profile", display_name="Other Profile",
            status=Card.Status.PUBLISHED,
        )
        self.links_url = f"/api/tenants/{self.tenant.slug}/cards/{self.card.id}/links/"

    def test_editor_can_create_update_and_delete_link(self):
        self.client.force_authenticate(self.editor)
        created = self.client.post(self.links_url, {
            "kind": "whatsapp", "label": "WhatsApp",
            "url": "https://wa.me/966500000000", "sort_order": 1, "is_visible": True,
        }, format="json")
        self.assertEqual(created.status_code, 201)
        link_id = created.data["id"]
        changed = self.client.patch(f"{self.links_url}{link_id}/", {
            "label": "Contact on WhatsApp", "sort_order": 2,
        }, format="json")
        self.assertEqual(changed.status_code, 200)
        self.assertEqual(changed.data["label"], "Contact on WhatsApp")
        self.assertEqual(self.client.delete(f"{self.links_url}{link_id}/").status_code, 204)
        self.assertFalse(CardLink.objects.filter(pk=link_id).exists())

    def test_viewer_can_list_but_cannot_create_or_change_links(self):
        link = CardLink.objects.create(
            card=self.card, kind=CardLink.Kind.WEBSITE,
            label="Website", url="https://example.com",
        )
        self.client.force_authenticate(self.viewer)
        self.assertEqual(self.client.get(self.links_url).status_code, 200)
        self.assertEqual(self.client.post(self.links_url, {
            "kind": "website", "label": "New", "url": "https://example.org",
        }, format="json").status_code, 404)
        self.assertEqual(self.client.patch(f"{self.links_url}{link.id}/", {
            "label": "Changed",
        }, format="json").status_code, 404)

    def test_link_routes_are_tenant_scoped(self):
        foreign_link = CardLink.objects.create(
            card=self.other_card, kind=CardLink.Kind.WEBSITE,
            label="Foreign", url="https://example.net",
        )
        self.client.force_authenticate(self.owner)
        self.assertEqual(self.client.get(
            f"{self.links_url}{foreign_link.id}/"
        ).status_code, 404)
        self.assertEqual(self.client.post(
            f"/api/tenants/{self.tenant.slug}/cards/{self.other_card.id}/links/",
            {"kind": "website", "label": "Spoof", "url": "https://example.org"},
            format="json",
        ).status_code, 404)

    def test_rejects_executable_insecure_and_wrong_kind_destinations(self):
        self.client.force_authenticate(self.editor)
        cases = [
            ("website", "javascript:alert(1)"),
            ("website", "http://example.com"),
            ("whatsapp", "https://evil.example/966500000000"),
            ("phone", "https://example.com"),
            ("email", "mailto:not-an-email"),
            ("website", "https://127.0.0.1/admin"),
            ("website", "https://printer.local/admin"),
            ("website", "https://example.com:invalid/path"),
            ("website", "https://example.com/path with spaces"),
            ("website", "https://example.com\\@evil.example"),
        ]
        for kind, url in cases:
            with self.subTest(kind=kind, url=url):
                response = self.client.post(self.links_url, {
                    "kind": kind, "label": "Unsafe", "url": url,
                }, format="json")
                self.assertEqual(response.status_code, 400)
        self.assertEqual(CardLink.objects.filter(card=self.card).count(), 0)

    def test_accepts_valid_phone_and_email_link_schemes(self):
        self.client.force_authenticate(self.editor)
        phone = self.client.post(self.links_url, {
            "kind": "phone", "label": "Call", "url": "tel:+966500000000",
        }, format="json")
        email = self.client.post(self.links_url, {
            "kind": "email", "label": "Email", "url": "mailto:hello@example.com",
        }, format="json")
        self.assertEqual(phone.status_code, 201)
        self.assertEqual(email.status_code, 201)

    def test_changing_kind_revalidates_existing_destination(self):
        link = CardLink.objects.create(
            card=self.card, kind=CardLink.Kind.WEBSITE,
            label="Website", url="https://example.com",
        )
        self.client.force_authenticate(self.editor)
        response = self.client.patch(f"{self.links_url}{link.id}/", {
            "kind": "phone",
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_hidden_link_cannot_be_made_visible_through_public_api(self):
        CardLink.objects.create(
            card=self.card, kind=CardLink.Kind.WEBSITE,
            label="Private Link", url="https://example.com/private",
            is_visible=False,
        )
        response = self.client.get("/api/public/cards/sample-profile/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["links"], [])


class PublicCardApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(email="public-owner@example.test", password="Unique-Owner-Password-2026!")
        self.tenant = Tenant.objects.create(name="Public Workspace", slug="public-api-workspace")
        Membership.objects.create(tenant=self.tenant, user=self.user, role=Membership.Role.OWNER)
        self.card = Card.objects.create(
            tenant=self.tenant, slug="public-api-profile",
            display_name="Public Person", job_title="Consultant",
            company="Example Co", bio="Public biography",
            phone="+966500000000", email="hello@example.com",
            website="https://example.com", location="Jeddah",
            status=Card.Status.PUBLISHED,
        )
        CardLink.objects.create(
            card=self.card, kind=CardLink.Kind.WHATSAPP,
            label="WhatsApp", url="https://wa.me/966500000000", sort_order=2,
        )
        CardLink.objects.create(
            card=self.card, kind=CardLink.Kind.WEBSITE,
            label="Website", url="https://example.com", sort_order=1,
            is_visible=False,
        )

    def test_public_endpoint_returns_allowlisted_profile_and_visible_links(self):
        response = self.client.get("/api/public/cards/public-api-profile/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["display_name"], "Public Person")
        self.assertEqual([link["label"] for link in response.data["links"]], ["WhatsApp"])
        self.assertNotIn("tenant", response.data)
        self.assertNotIn("status", response.data)
        self.assertNotIn("id", response.data)
        self.assertNotIn("is_visible", response.data["links"][0])

    def test_public_endpoint_needs_no_login(self):
        response = self.client.get("/api/public/cards/public-api-profile/")
        self.assertEqual(response.status_code, 200)

    def test_draft_disabled_and_unknown_profiles_are_hidden(self):
        for state in (Card.Status.DRAFT, Card.Status.DISABLED):
            with self.subTest(state=state):
                self.card.status = state
                self.card.save(update_fields=["status"])
                self.assertEqual(
                    self.client.get("/api/public/cards/public-api-profile/").status_code,
                    404,
                )
        self.assertEqual(self.client.get("/api/public/cards/does-not-exist/").status_code, 404)

    def test_inactive_tenant_hides_public_profile(self):
        self.tenant.is_active = False
        self.tenant.save(update_fields=["is_active"])
        self.assertEqual(self.client.get("/api/public/cards/public-api-profile/").status_code, 404)
