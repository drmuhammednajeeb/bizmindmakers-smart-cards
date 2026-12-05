from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.cards.models import Card
from apps.organizations.models import Membership, Tenant


class PublicCardAssetsTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.tenant = Tenant.objects.create(name="Assets Workspace", slug="assets-workspace")
        self.user = User.objects.create_user(
            email="assets-owner@example.test",
            password="Unique-Assets-Password-2026!",
        )
        Membership.objects.create(tenant=self.tenant, user=self.user, role=Membership.Role.OWNER)
        self.card = Card.objects.create(
            tenant=self.tenant,
            slug="assets-profile",
            display_name="Dr Example",
            job_title="Consultant",
            company="Example Clinic",
            phone="+966500000000",
            email="dr@example.test",
            website="https://example.test",
            location="Jeddah",
            status=Card.Status.PUBLISHED,
        )

    def test_qr_endpoint_returns_svg_for_public_card_url(self):
        response = self.client.get("/api/public/cards/assets-profile/qr/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/svg+xml")
        self.assertIn(b"<svg", response.content)
        self.assertIn(b"/c/assets-profile/", response.content)

    def test_vcard_endpoint_returns_contact_file(self):
        response = self.client.get("/api/public/cards/assets-profile/vcard/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response["Content-Type"].startswith("text/vcard"))
        self.assertIn('attachment; filename="assets-profile.vcf"', response["Content-Disposition"])
        self.assertIn(b"BEGIN:VCARD", response.content)
        self.assertIn(b"FN:Dr Example", response.content)
        self.assertIn(b"TEL;TYPE=CELL:+966500000000", response.content)
        self.assertIn(b"EMAIL;TYPE=INTERNET:dr@example.test", response.content)

    def test_assets_are_unavailable_for_unpublished_cards(self):
        self.card.status = Card.Status.DRAFT
        self.card.save(update_fields=["status"])
        self.assertEqual(self.client.get("/api/public/cards/assets-profile/qr/").status_code, 404)
        self.assertEqual(self.client.get("/api/public/cards/assets-profile/vcard/").status_code, 404)
