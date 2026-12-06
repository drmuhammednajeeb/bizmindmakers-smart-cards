from datetime import timedelta
from io import BytesIO
import tempfile

from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.cards.models import Card, CardEvent, CardLink
from apps.organizations.models import Membership, Tenant


class CardAnalyticsTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.owner = User.objects.create_user(
            email="analytics-owner@example.test",
            password="Unique-Analytics-Password-2026!",
        )
        self.tenant = Tenant.objects.create(name="Analytics Workspace", slug="analytics-workspace")
        Membership.objects.create(tenant=self.tenant, user=self.owner, role=Membership.Role.OWNER)
        self.card = Card.objects.create(
            tenant=self.tenant,
            slug="analytics-profile",
            display_name="Analytics Profile",
            status=Card.Status.PUBLISHED,
        )
        self.link = CardLink.objects.create(
            card=self.card,
            kind=CardLink.Kind.SOCIAL,
            label="LinkedIn",
            url="https://www.linkedin.com/",
            is_visible=True,
        )

    def test_public_views_are_attributed_by_source(self):
        for source in ("qr", "nfc", "share"):
            response = self.client.get(f"/api/public/cards/{self.card.slug}/?src={source}")
            self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(
                CardEvent.objects.filter(card=self.card, event_type=CardEvent.EventType.VIEW)
                .order_by("source").values_list("source", flat=True)
            ),
            ["nfc", "qr", "share"],
        )

    def test_invalid_source_is_recorded_as_unknown(self):
        response = self.client.get(f"/api/public/cards/{self.card.slug}/?src=forged")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            CardEvent.objects.filter(
                card=self.card,
                event_type=CardEvent.EventType.VIEW,
                source=CardEvent.Source.UNKNOWN,
            ).exists()
        )

    def test_tracked_click_redirects_only_to_saved_visible_link(self):
        profile = self.client.get(f"/api/public/cards/{self.card.slug}/?src=qr")
        self.assertEqual(profile.status_code, 200)
        click_url = profile.data["links"][0]["click_url"]
        response = self.client.get(click_url)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], self.link.url)
        event = CardEvent.objects.get(card=self.card, event_type=CardEvent.EventType.CLICK)
        self.assertEqual(event.link_id, self.link.id)
        self.assertEqual(event.source, CardEvent.Source.QR)

    def test_hidden_link_cannot_be_used_for_tracked_redirect(self):
        self.link.is_visible = False
        self.link.save(update_fields=["is_visible"])
        response = self.client.get(
            f"/api/public/cards/{self.card.slug}/links/{self.link.id}/click/?src=nfc"
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(CardEvent.objects.filter(event_type=CardEvent.EventType.CLICK).exists())

    def test_tracked_phone_link_redirects_to_saved_tel_destination(self):
        phone = CardLink.objects.create(
            card=self.card, kind=CardLink.Kind.PHONE,
            label="Call", url="tel:+966500000000", is_visible=True,
        )
        response = self.client.get(
            f"/api/public/cards/{self.card.slug}/links/{phone.id}/click/?src=nfc"
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "tel:+966500000000")

    def test_native_phone_email_and_website_actions_are_tracked_and_redirected(self):
        self.card.phone = "+966500000000"
        self.card.email = "owner@example.test"
        self.card.website = "https://example.test/profile"
        self.card.save()

        expected = {
            "phone": "tel:+966500000000",
            "email": "mailto:owner@example.test",
            "website": "https://example.test/profile",
        }
        for action, destination in expected.items():
            response = self.client.get(
                f"/api/public/cards/{self.card.slug}/actions/{action}/click/?src=qr"
            )
            self.assertEqual(response.status_code, 302)
            self.assertEqual(response["Location"], destination)

        events = CardEvent.objects.filter(
            card=self.card, event_type=CardEvent.EventType.CLICK
        ).order_by("action")
        self.assertEqual(
            list(events.values_list("action", flat=True)),
            ["email", "phone", "website"],
        )
        self.assertEqual(
            set(events.values_list("source", flat=True)),
            {"qr"},
        )

    def test_native_whatsapp_action_is_tracked_and_redirects_to_official_url(self):
        self.card.whatsapp_phone = "966512345678"
        self.card.save(update_fields=["whatsapp_phone"])
        profile = self.client.get(f"/api/public/cards/{self.card.slug}/?src=qr")
        self.assertEqual(profile.status_code, 200)
        self.assertEqual(profile.data["whatsapp_phone"], "966512345678")

        response = self.client.get(
            f"/api/public/cards/{self.card.slug}/actions/whatsapp/click/?src=qr"
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], "https://wa.me/966512345678")
        self.assertTrue(
            CardEvent.objects.filter(
                card=self.card,
                event_type=CardEvent.EventType.CLICK,
                action=CardEvent.Action.WHATSAPP,
                source=CardEvent.Source.QR,
            ).exists()
        )

    def test_profile_image_upload_and_public_photo_endpoint(self):
        image_buffer = BytesIO()
        Image.new("RGB", (96, 96), color="navy").save(image_buffer, format="PNG")
        image_file = SimpleUploadedFile(
            "profile.png", image_buffer.getvalue(), content_type="image/png"
        )
        self.client.force_authenticate(user=self.owner)
        with tempfile.TemporaryDirectory() as media_dir:
            with override_settings(MEDIA_ROOT=media_dir):
                response = self.client.post(
                    f"/api/tenants/{self.tenant.slug}/cards/",
                    {
                        "slug": "photo-profile",
                        "display_name": "Photo Profile",
                        "status": "published",
                        "whatsapp_phone": "+966 512-345-678",
                        "profile_image": image_file,
                    },
                    format="multipart",
                )
                self.assertEqual(response.status_code, 201, response.data)
                self.assertEqual(response.data["whatsapp_phone"], "966512345678")
                self.assertTrue(response.data["profile_image_url"].endswith(
                    f"/api/tenants/{self.tenant.slug}/cards/{response.data['id']}/photo/"
                ))
                photo_response = self.client.get(response.data["profile_image_url"])
                self.assertEqual(photo_response.status_code, 200)
                self.assertEqual(photo_response["Content-Type"], "image/png")
                self.assertTrue(b"".join(photo_response.streaming_content).startswith(bytes.fromhex("89504e47")))
                self.assertTrue(b"".join(photo_response.streaming_content).startswith(bytes.fromhex("89504e47")))
                public_profile = self.client.get("/api/public/cards/photo-profile/")
                self.assertEqual(public_profile.status_code, 200)
                self.assertTrue(public_profile.data["profile_image_url"].endswith("/api/public/cards/photo-profile/photo/"))
                public_photo = self.client.get("/api/public/cards/photo-profile/photo/")
                self.assertEqual(public_photo.status_code, 200)
                self.assertEqual(public_photo["Content-Type"], "image/png")
                self.assertTrue(b"".join(public_photo.streaming_content).startswith(bytes.fromhex("89504e47")))

    def test_profile_image_upload_rejects_non_image_content(self):
        bad_file = SimpleUploadedFile(
            "not-image.png", b"this is not an image", content_type="image/png"
        )
        self.client.force_authenticate(user=self.owner)
        response = self.client.post(
            f"/api/tenants/{self.tenant.slug}/cards/",
            {
                "slug": "invalid-photo-profile",
                "display_name": "Invalid Photo",
                "profile_image": bad_file,
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("profile_image", response.data)

    def test_native_action_without_configured_destination_is_not_available(self):
        response = self.client.get(
            f"/api/public/cards/{self.card.slug}/actions/phone/click/"
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(CardEvent.objects.filter(event_type=CardEvent.EventType.CLICK).exists())

    def test_vcard_download_is_recorded_as_native_action(self):
        response = self.client.get(
            f"/api/public/cards/{self.card.slug}/vcard/?src=nfc"
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("BEGIN:VCARD", response.content.decode())
        event = CardEvent.objects.get(
            card=self.card,
            event_type=CardEvent.EventType.CLICK,
            action=CardEvent.Action.VCARD,
        )
        self.assertEqual(event.source, CardEvent.Source.NFC)

    def test_probable_preview_bots_do_not_inflate_view_counts(self):
        response = self.client.get(
            f"/api/public/cards/{self.card.slug}/?src=share",
            HTTP_USER_AGENT="WhatsAppBot/2.0",
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(CardEvent.objects.filter(event_type=CardEvent.EventType.VIEW).exists())

    def test_analytics_are_scoped_to_authenticated_tenant(self):
        CardEvent.objects.create(
            tenant=self.tenant, card=self.card,
            event_type=CardEvent.EventType.VIEW, source=CardEvent.Source.QR,
        )
        CardEvent.objects.create(
            tenant=self.tenant, card=self.card, link=self.link,
            event_type=CardEvent.EventType.CLICK, source=CardEvent.Source.QR,
        )
        other_owner = User.objects.create_user(
            email="other-analytics-owner@example.test",
            password="Unique-Other-Analytics-2026!",
        )
        other_tenant = Tenant.objects.create(name="Other Workspace", slug="other-analytics-workspace")
        Membership.objects.create(
            tenant=other_tenant, user=other_owner, role=Membership.Role.OWNER
        )
        other_card = Card.objects.create(
            tenant=other_tenant, slug="other-analytics-card",
            display_name="Other Card", status=Card.Status.PUBLISHED,
        )
        CardEvent.objects.create(
            tenant=other_tenant, card=other_card,
            event_type=CardEvent.EventType.VIEW, source=CardEvent.Source.NFC,
        )

        self.client.force_authenticate(user=self.owner)
        response = self.client.get(f"/api/tenants/{self.tenant.slug}/analytics/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["total_views"], 1)
        self.assertEqual(response.data["total_clicks"], 1)
        self.assertEqual(response.data["views_by_source"], [{"source": "qr", "count": 1}])
        self.assertEqual(response.data["clicks_by_source"], [{"source": "qr", "count": 1}])
        self.assertEqual([item["slug"] for item in response.data["cards"]], [self.card.slug])
        self.assertEqual(response.data["links"][0]["label"], "LinkedIn")

        self.client.force_authenticate(user=other_owner)
        denied = self.client.get(f"/api/tenants/{self.tenant.slug}/analytics/")
        self.assertEqual(denied.status_code, 404)

    @override_settings(ANALYTICS_RETENTION_DAYS=365)
    def test_retention_command_deletes_expired_events_only(self):
        expired = CardEvent.objects.create(
            tenant=self.tenant, card=self.card,
            event_type=CardEvent.EventType.VIEW, source=CardEvent.Source.DIRECT,
        )
        recent = CardEvent.objects.create(
            tenant=self.tenant, card=self.card,
            event_type=CardEvent.EventType.VIEW, source=CardEvent.Source.QR,
        )
        CardEvent.objects.filter(pk=expired.pk).update(
            created_at=timezone.now() - timedelta(days=400)
        )
        call_command("prune_card_events")
        self.assertFalse(CardEvent.objects.filter(pk=expired.pk).exists())
        self.assertTrue(CardEvent.objects.filter(pk=recent.pk).exists())

    def test_analytics_requires_membership(self):
        response = self.client.get(f"/api/tenants/{self.tenant.slug}/analytics/")
        self.assertIn(response.status_code, (401, 403))
