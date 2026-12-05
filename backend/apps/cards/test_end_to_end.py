from django.test import TestCase, override_settings
from rest_framework.test import APIClient


@override_settings(
    REST_FRAMEWORK={
        "DEFAULT_AUTHENTICATION_CLASSES": [
            "rest_framework.authentication.SessionAuthentication",
        ],
        "DEFAULT_PERMISSION_CLASSES": [
            "rest_framework.permissions.IsAuthenticated",
        ],
        "DEFAULT_THROTTLE_RATES": {
            "login": "100/hour",
            "register": "100/hour",
            "public_card": "1000/hour",
        },
    }
)
class CustomerJourneyEndToEndTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def register_customer(self, *, email, full_name, workspace_name):
        response = self.client.post(
            "/api/auth/register/",
            {
                "email": email,
                "password": "Unique-E2E-Password-2026!Secure",
                "full_name": full_name,
                "workspace_name": workspace_name,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(len(response.data["workspaces"]), 1)
        return response.data["workspaces"][0]

    def test_customer_registration_to_public_card_qr_and_vcard(self):
        workspace = self.register_customer(
            email="journey-owner@example.test",
            full_name="Journey Owner",
            workspace_name="Journey Workspace",
        )
        tenant_slug = workspace["slug"]

        # Verify the registration-created session can access its own workspace.
        me = self.client.get("/api/auth/me/")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["email"], "journey-owner@example.test")
        self.assertEqual(
            self.client.get(f"/api/tenants/{tenant_slug}/").status_code, 200
        )

        # Create the card as a draft, then add WhatsApp and social destinations.
        cards_url = f"/api/tenants/{tenant_slug}/cards/"
        created = self.client.post(
            cards_url,
            {
                "slug": "journey-owner-card",
                "display_name": "Journey Owner",
                "job_title": "Business Consultant",
                "company": "BizmindMakers",
                "bio": "A public professional profile.",
                "phone": "+966500000001",
                "email": "journey-owner@example.test",
                "website": "https://example.test",
                "location": "Jeddah, Saudi Arabia",
            },
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.data)
        card_id = created.data["id"]
        self.assertEqual(created.data["status"], "draft")

        links_url = f"{cards_url}{card_id}/links/"
        whatsapp = self.client.post(
            links_url,
            {
                "kind": "whatsapp",
                "label": "WhatsApp",
                "url": "https://wa.me/966500000001",
                "sort_order": 1,
                "is_visible": True,
            },
            format="json",
        )
        self.assertEqual(whatsapp.status_code, 201, whatsapp.data)

        social = self.client.post(
            links_url,
            {
                "kind": "social",
                "label": "LinkedIn",
                "url": "https://www.linkedin.com/in/journey-owner",
                "sort_order": 2,
                "is_visible": True,
            },
            format="json",
        )
        self.assertEqual(social.status_code, 201, social.data)

        hidden = self.client.post(
            links_url,
            {
                "kind": "website",
                "label": "Private campaign",
                "url": "https://example.test/private-campaign",
                "sort_order": 3,
                "is_visible": False,
            },
            format="json",
        )
        self.assertEqual(hidden.status_code, 201, hidden.data)

        published = self.client.patch(
            f"{cards_url}{card_id}/",
            {"status": "published"},
            format="json",
        )
        self.assertEqual(published.status_code, 200, published.data)
        self.assertEqual(published.data["status"], "published")

        # Public profile exposes only allow-listed profile data and visible links.
        public_url = "/api/public/cards/journey-owner-card/"
        public = self.client.get(public_url)
        self.assertEqual(public.status_code, 200, public.data)
        self.assertEqual(public.data["display_name"], "Journey Owner")
        self.assertEqual(
            [item["label"] for item in public.data["links"]],
            ["WhatsApp", "LinkedIn"],
        )
        self.assertNotIn("tenant", public.data)
        self.assertNotIn("status", public.data)
        self.assertNotIn("id", public.data)

        # QR endpoint returns a real SVG asset and vCard contains contact fields.
        qr = self.client.get(f"{public_url}qr/")
        self.assertEqual(qr.status_code, 200)
        self.assertEqual(qr["Content-Type"], "image/svg+xml")
        self.assertIn(b"<svg", qr.content)

        vcard = self.client.get(f"{public_url}vcard/")
        self.assertEqual(vcard.status_code, 200)
        self.assertTrue(vcard["Content-Type"].startswith("text/vcard"))
        self.assertIn("attachment;", vcard["Content-Disposition"])
        self.assertIn(b"BEGIN:VCARD", vcard.content)
        self.assertIn(b"FN:Journey Owner", vcard.content)
        self.assertIn(b"TEL;TYPE=CELL:+966500000001", vcard.content)
        self.assertIn(b"EMAIL;TYPE=INTERNET:journey-owner@example.test", vcard.content)
        self.assertIn(b"URL:https://testserver/c/journey-owner-card/", vcard.content)

        # A second, unrelated customer must not see or manipulate the first tenant.
        self.client.logout()
        second_workspace = self.register_customer(
            email="journey-second@example.test",
            full_name="Second Customer",
            workspace_name="Second Customer Workspace",
        )
        second_slug = second_workspace["slug"]
        second_cards = self.client.get(f"/api/tenants/{second_slug}/cards/")
        self.assertEqual(second_cards.status_code, 200)
        self.assertEqual(second_cards.data, [])

        self.assertEqual(
            self.client.get(f"/api/tenants/{tenant_slug}/cards/").status_code, 404
        )
        self.assertEqual(
            self.client.get(f"{cards_url}{card_id}/").status_code, 404
        )
        self.assertEqual(
            self.client.patch(
                f"{cards_url}{card_id}/",
                {"display_name": "Unauthorized change"},
                format="json",
            ).status_code,
            404,
        )

        # Public card remains publicly readable, but the second tenant has no access
        # to the owner's private workspace APIs.
        self.assertEqual(self.client.get(public_url).status_code, 200)
