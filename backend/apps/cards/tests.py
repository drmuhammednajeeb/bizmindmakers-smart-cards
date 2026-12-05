from django.contrib.auth import get_user_model
from django.conf import settings
from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.organizations.models import Membership, Organization
from .models import Card, CardLink, CardTheme

User = get_user_model()


class CardTenantAPITests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.owner = User.objects.create_user(email="card-owner@example.com", password="Strong-pass-123")
        self.editor = User.objects.create_user(email="card-editor@example.com", password="Strong-pass-123")
        self.viewer = User.objects.create_user(email="card-viewer@example.com", password="Strong-pass-123")
        self.foreign_user = User.objects.create_user(email="foreign-owner@example.com", password="Strong-pass-123")
        self.organization = Organization.objects.create(name="Cards Clinic", slug="cards-clinic")
        self.foreign_organization = Organization.objects.create(name="Foreign Cards", slug="foreign-cards")
        Membership.objects.create(organization=self.organization, user=self.owner, role=Membership.Role.OWNER)
        Membership.objects.create(organization=self.organization, user=self.editor, role=Membership.Role.EDITOR)
        Membership.objects.create(organization=self.organization, user=self.viewer, role=Membership.Role.VIEWER)
        Membership.objects.create(organization=self.foreign_organization, user=self.foreign_user, role=Membership.Role.OWNER)
        self.collection_url = f"/api/v1/cards/organizations/{self.organization.id}/cards/"

    def authenticate(self, user):
        self.client.force_authenticate(user=user)

    def make_card(self, **overrides):
        values = {
            "organization": self.organization,
            "title": "Professional Card",
            "slug": "professional-card",
            "status": Card.Status.DRAFT,
            "display_name": "Dr Example",
            "email": "doctor@example.com",
            "phone": "+966500000000",
            "whatsapp": "+966500000000",
            "address": "Jeddah",
            "city": "Jeddah",
            "country": "Saudi Arabia",
        }
        values.update(overrides)
        return Card.objects.create(**values)

    def test_owner_can_create_card_and_default_theme(self):
        self.authenticate(self.owner)
        response = self.client.post(
            self.collection_url,
            {
                "title": "New Professional Card",
                "slug": "new-professional-card",
                "display_name": "Dr New",
                "job_title": "Consultant",
                "company": "Example Group",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        card = Card.objects.get(slug="new-professional-card")
        self.assertEqual(card.organization, self.organization)
        self.assertTrue(CardTheme.objects.filter(card=card).exists())
        self.assertEqual(response.data["theme"]["preset"], CardTheme.Preset.MIDNIGHT_GOLD)
        self.assertEqual(response.data["public_url"], f"{settings.CARD_PUBLIC_BASE_URL.rstrip('/')}/new-professional-card/")

    def test_viewer_can_list_but_cannot_create_cards(self):
        self.make_card()
        self.authenticate(self.viewer)
        listing = self.client.get(self.collection_url)
        create = self.client.post(
            self.collection_url,
            {"title": "Viewer Card", "slug": "viewer-card", "display_name": "Viewer"},
            format="json",
        )
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(len(listing.data), 1)
        self.assertEqual(create.status_code, 404)

    def test_editor_can_create_and_publish_card(self):
        self.authenticate(self.editor)
        created = self.client.post(
            self.collection_url,
            {"title": "Editor Card", "slug": "editor-card", "display_name": "Editor"},
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        updated = self.client.patch(
            f"{self.collection_url}{created.data['id']}/",
            {"status": Card.Status.PUBLISHED},
            format="json",
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["status"], Card.Status.PUBLISHED)

    def test_cross_tenant_card_lookup_returns_404(self):
        foreign_card = Card.objects.create(
            organization=self.foreign_organization,
            title="Foreign Card",
            slug="foreign-card",
            display_name="Foreign",
        )
        self.authenticate(self.owner)
        response = self.client.get(f"{self.collection_url}{foreign_card.id}/")
        self.assertEqual(response.status_code, 404)

    def test_archived_card_is_removed_from_tenant_list_and_public_view(self):
        card = self.make_card(status=Card.Status.PUBLISHED)
        self.authenticate(self.owner)
        response = self.client.delete(f"{self.collection_url}{card.id}/")
        self.assertEqual(response.status_code, 204)
        self.assertTrue(Card.objects.get(id=card.id).is_archived)
        public = self.client.get(f"/api/v1/cards/public/cards/{card.slug}/")
        self.assertEqual(public.status_code, 404)
        listing = self.client.get(self.collection_url)
        self.assertEqual(len(listing.data), 0)

    def test_public_card_hides_private_contact_fields(self):
        card = self.make_card(
            status=Card.Status.PUBLISHED,
            show_email=False,
            show_phone=True,
            show_address=False,
        )
        CardTheme.objects.create(card=card)
        response = APIClient().get(f"/api/v1/cards/public/cards/{card.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("email", response.data)
        self.assertIn("phone", response.data)
        self.assertIn("whatsapp", response.data)
        self.assertNotIn("address", response.data)
        self.assertNotIn("city", response.data)
        self.assertNotIn("organization", response.data)
        self.assertNotIn("status", response.data)

    def test_public_card_is_not_visible_until_published(self):
        card = self.make_card(status=Card.Status.DRAFT)
        response = APIClient().get(f"/api/v1/cards/public/cards/{card.slug}/")
        self.assertEqual(response.status_code, 404)

    def test_inactive_organization_public_card_is_hidden(self):
        card = self.make_card(status=Card.Status.PUBLISHED)
        self.organization.is_active = False
        self.organization.save(update_fields=["is_active"])
        response = APIClient().get(f"/api/v1/cards/public/cards/{card.slug}/")
        self.assertEqual(response.status_code, 404)

    def test_website_rejects_non_http_scheme(self):
        self.authenticate(self.owner)
        response = self.client.post(
            self.collection_url,
            {
                "title": "Invalid URL Card",
                "slug": "invalid-url-card",
                "display_name": "Invalid",
                "website": "ftp://files.example.test/profile",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_link_is_scoped_and_only_active_links_are_public(self):
        card = self.make_card(status=Card.Status.PUBLISHED)
        CardTheme.objects.create(card=card)
        active = CardLink.objects.create(
            card=card,
            kind=CardLink.Kind.LINKEDIN,
            label="LinkedIn",
            url="https://www.linkedin.com/in/example",
        )
        CardLink.objects.create(
            card=card,
            kind=CardLink.Kind.INSTAGRAM,
            label="Instagram",
            url="https://www.instagram.com/example",
            is_active=False,
        )
        public = APIClient().get(f"/api/v1/cards/public/cards/{card.slug}/")
        self.assertEqual(public.status_code, 200)
        self.assertEqual(len(public.data["links"]), 1)
        self.assertEqual(public.data["links"][0]["kind"], CardLink.Kind.LINKEDIN)

        self.authenticate(self.owner)
        scoped = self.client.get(f"{self.collection_url}{card.id}/links/")
        self.assertEqual(scoped.status_code, 200)
        self.assertEqual([row["id"] for row in scoped.data], [str(active.id)])

    def test_viewer_cannot_manage_links(self):
        card = self.make_card()
        self.authenticate(self.viewer)
        response = self.client.post(
            f"{self.collection_url}{card.id}/links/",
            {"kind": CardLink.Kind.WEBSITE, "label": "Website", "url": "https://example.com"},
            format="json",
        )
        self.assertEqual(response.status_code, 404)

    def test_link_update_is_written_to_audit_log(self):
        from apps.platform.models import AuditLog

        card = self.make_card()
        link = CardLink.objects.create(
            card=card,
            kind=CardLink.Kind.LINKEDIN,
            label="LinkedIn",
            url="https://www.linkedin.com/in/before",
        )
        self.authenticate(self.owner)
        response = self.client.patch(
            f"{self.collection_url}{card.id}/links/{link.id}/",
            {"label": "Professional Profile"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["label"], "Professional Profile")
        event = AuditLog.objects.get(
            action="card.link_updated",
            target_type="card_link",
            target_id=str(link.id),
        )
        self.assertEqual(event.organization_id, self.organization.id)
        self.assertEqual(event.metadata["updated_fields"], ["label"])

    def test_theme_rejects_invalid_hex_colors(self):
        card = self.make_card()
        CardTheme.objects.create(card=card)
        self.authenticate(self.owner)
        response = self.client.patch(
            f"{self.collection_url}{card.id}/theme/",
            {"accent_color": "gold"},
            format="json",
        )
        self.assertEqual(response.status_code, 400)

    def test_public_contact_fields_appear_only_when_explicitly_enabled(self):
        card = self.make_card(
            status=Card.Status.PUBLISHED,
            show_email=True,
            show_phone=True,
            show_address=True,
        )
        CardTheme.objects.create(card=card)
        response = APIClient().get(f"/api/v1/cards/public/cards/{card.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["email"], "doctor@example.com")
        self.assertEqual(response.data["phone"], "+966500000000")
        self.assertEqual(response.data["address"], "Jeddah")

    def test_owner_can_create_card_link_and_audit_it(self):
        from apps.platform.models import AuditLog

        card = self.make_card()
        self.authenticate(self.owner)
        response = self.client.post(
            f"{self.collection_url}{card.id}/links/",
            {"kind": CardLink.Kind.WEBSITE, "label": "Website", "url": "https://example.test"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        link = CardLink.objects.get(card=card, url="https://example.test")
        self.assertEqual(response.data["id"], str(link.id))
        self.assertTrue(AuditLog.objects.filter(
            actor=self.owner, action="card.link_created", target_id=str(link.id)
        ).exists())

    def test_owner_can_disable_card_link_and_audit_it(self):
        from apps.platform.models import AuditLog

        card = self.make_card()
        link = CardLink.objects.create(
            card=card, kind=CardLink.Kind.LINKEDIN,
            label="LinkedIn", url="https://linkedin.example.test/profile",
        )
        self.authenticate(self.owner)
        response = self.client.delete(
            f"{self.collection_url}{card.id}/links/{link.id}/"
        )
        self.assertEqual(response.status_code, 204)
        link.refresh_from_db()
        self.assertFalse(link.is_active)
        self.assertTrue(AuditLog.objects.filter(
            actor=self.owner, action="card.link_disabled", target_id=str(link.id)
        ).exists())

    def test_owner_can_get_default_theme_when_missing(self):
        card = self.make_card()
        self.authenticate(self.owner)
        response = self.client.get(f"{self.collection_url}{card.id}/theme/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["preset"], CardTheme.Preset.MIDNIGHT_GOLD)
        self.assertTrue(CardTheme.objects.filter(card=card).exists())

    def test_owner_can_update_card_theme_and_audit_it(self):
        from apps.platform.models import AuditLog

        card = self.make_card()
        CardTheme.objects.create(card=card)
        self.authenticate(self.owner)
        response = self.client.patch(
            f"{self.collection_url}{card.id}/theme/",
            {"preset": CardTheme.Preset.ROYAL_NAVY, "primary_color": "#123456"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["preset"], CardTheme.Preset.ROYAL_NAVY)
        self.assertEqual(response.data["primary_color"], "#123456")
        self.assertTrue(AuditLog.objects.filter(
            actor=self.owner, action="card.theme_updated", target_id=str(card.id)
        ).exists())

    def test_public_api_returns_null_theme_when_theme_is_missing(self):
        card = self.make_card(status=Card.Status.PUBLISHED)
        response = APIClient().get(f"/api/v1/cards/public/cards/{card.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.data["theme"])


@override_settings(CARD_PUBLIC_BASE_URL="https://cards.example.test/c/")
class PublicCardExportTests(TestCase):
    def setUp(self):
        cache.clear()
        self.organization = Organization.objects.create(name="Export Clinic", slug="export-clinic")
        self.card = Card.objects.create(
            organization=self.organization,
            title="Export Card",
            slug="export-card",
            status=Card.Status.PUBLISHED,
            display_name="Dr Example",
            job_title="Consultant",
            company="Example, Group",
            bio="First line; second line",
            email="doctor@example.com",
            phone="+966500000000",
            whatsapp="+966511111111",
            website="https://example.com",
            address="King Road",
            city="Jeddah",
            country="Saudi Arabia",
            show_email=False,
            show_phone=True,
            show_address=False,
        )
        CardTheme.objects.create(card=self.card)

    def test_public_api_returns_canonical_and_nfc_url_metadata(self):
        response = APIClient().get(f"/api/v1/cards/public/cards/{self.card.slug}/")
        self.assertEqual(response.status_code, 200)
        expected = "https://cards.example.test/c/export-card/"
        self.assertEqual(response.data["public_url"], expected)
        self.assertEqual(response.data["nfc_url"], expected)
        self.assertEqual(response.data["qr_url"], "/api/v1/cards/public/cards/export-card/qr.svg")
        self.assertEqual(response.data["vcard_url"], "/api/v1/cards/public/cards/export-card/vcard/")

    def test_qr_endpoint_returns_svg_for_published_card(self):
        response = APIClient().get(f"/api/v1/cards/public/cards/{self.card.slug}/qr.svg")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/svg+xml")
        self.assertIn(b"<svg", response.content)

    def test_qr_endpoint_hides_unpublished_cards(self):
        self.card.status = Card.Status.DRAFT
        self.card.save(update_fields=["status"])
        response = APIClient().get(f"/api/v1/cards/public/cards/{self.card.slug}/qr.svg")
        self.assertEqual(response.status_code, 404)

    def test_vcard_respects_contact_visibility_and_escapes_text(self):
        response = APIClient().get(f"/api/v1/cards/public/cards/{self.card.slug}/vcard/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/vcard", response["Content-Type"])
        body = response.content.decode("utf-8")
        self.assertIn("BEGIN:VCARD\r\nVERSION:3.0", body)
        self.assertIn("FN:Dr Example", body)
        self.assertNotIn("doctor@example.com", body)
        self.assertIn("TEL;TYPE=CELL:+966500000000", body)
        self.assertIn("TEL;TYPE=CELL:+966511111111", body)
        self.assertNotIn("King Road", body)
        self.assertIn(r"ORG:Example\, Group", body)
        self.assertIn(r"NOTE:First line\; second line", body)
        self.assertTrue(response["Content-Disposition"].endswith('filename="export-card.vcf"'))

    def test_vcard_folds_long_utf8_lines_within_75_octets(self):
        self.card.bio = "استشاري أمراض القلب " * 20
        self.card.save(update_fields=["bio"])
        response = APIClient().get(
            f"/api/v1/cards/public/cards/{self.card.slug}/vcard/"
        )
        self.assertEqual(response.status_code, 200)
        physical_lines = response.content.decode("utf-8").rstrip("\r\n").split("\r\n")
        self.assertTrue(any(line.startswith(" ") for line in physical_lines))
        self.assertTrue(all(len(line.encode("utf-8")) <= 75 for line in physical_lines))

    def test_vcard_includes_only_contact_fields_explicitly_enabled(self):
        self.card.show_email = True
        self.card.show_address = True
        self.card.save(update_fields=["show_email", "show_address"])
        response = APIClient().get(f"/api/v1/cards/public/cards/{self.card.slug}/vcard/")
        body = response.content.decode("utf-8")
        self.assertIn("EMAIL;TYPE=INTERNET:doctor@example.com", body)
        self.assertIn("ADR;TYPE=WORK:;;King Road;Jeddah;;;Saudi Arabia", body)

    def test_vcard_endpoint_hides_unpublished_cards(self):
        self.card.status = Card.Status.PAUSED
        self.card.save(update_fields=["status"])
        response = APIClient().get(f"/api/v1/cards/public/cards/{self.card.slug}/vcard/")
        self.assertEqual(response.status_code, 404)



@override_settings(CARD_PUBLIC_BASE_URL="https://cards.example.test/c/")
class PublicCardPageTests(TestCase):
    def setUp(self):
        self.organization = Organization.objects.create(name="Public Clinic", slug="public-clinic")
        self.card = Card.objects.create(
            organization=self.organization,
            title="Public Profile",
            slug="public-profile",
            status=Card.Status.PUBLISHED,
            display_name="Dr Public",
            job_title="Consultant",
            company="Public Health",
            bio="<script>alert('xss')</script>Trusted care",
            email="private@example.com",
            phone="+966500000000",
            whatsapp="+966511111111",
            website="https://example.com",
            address="King Road",
            city="Jeddah",
            country="Saudi Arabia",
            show_email=False,
            show_phone=False,
            show_address=False,
        )
        CardTheme.objects.create(card=self.card)
        self.active_link = CardLink.objects.create(
            card=self.card,
            kind=CardLink.Kind.LINKEDIN,
            label="LinkedIn",
            url="https://www.linkedin.com/in/example",
        )
        CardLink.objects.create(
            card=self.card,
            kind=CardLink.Kind.INSTAGRAM,
            label="Hidden Link",
            url="https://www.instagram.com/example",
            is_active=False,
        )

    def test_published_card_has_rendered_arabic_first_public_page(self):
        response = self.client.get("/c/public-profile/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Dr Public")
        self.assertContains(response, 'lang="ar"')
        self.assertContains(response, "https://cards.example.test/c/public-profile/")
        self.assertContains(response, "/api/v1/cards/public/cards/public-profile/qr.svg")
        self.assertContains(response, "/api/v1/cards/public/cards/public-profile/vcard/")
        self.assertContains(response, 'property="og:type" content="profile"')
        self.assertContains(response, 'property="og:title" content="Dr Public — Public Health"')
        self.assertContains(response, 'property="og:url" content="https://cards.example.test/c/public-profile/"')
        self.assertContains(response, 'rel="canonical" href="https://cards.example.test/c/public-profile/"')
        self.assertContains(response, 'name="twitter:card" content="summary"')
        self.assertContains(response, "LinkedIn")
        self.assertNotContains(response, "Hidden Link")
        self.assertNotContains(response, "private@example.com")
        self.assertNotContains(response, "+966500000000")
        self.assertNotContains(response, "King Road")
        self.assertNotContains(response, "View location on map")

    def test_social_preview_uses_card_avatar_when_configured(self):
        self.card.avatar_url = "https://cdn.example.test/profile.png"
        self.card.save(update_fields=["avatar_url"])
        response = self.client.get("/c/public-profile/")
        self.assertContains(response, 'property="og:image" content="https://cdn.example.test/profile.png"')
        self.assertContains(response, 'name="twitter:card" content="summary_large_image"')

    def test_public_page_shows_address_and_map_link_only_when_enabled(self):
        self.card.show_address = True
        self.card.save(update_fields=["show_address"])
        response = self.client.get("/c/public-profile/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "King Road")
        self.assertContains(response, "Jeddah")
        self.assertContains(response, "Saudi Arabia")
        self.assertContains(response, "google.com/maps/search/")
        self.assertContains(response, "View location on map")

    def test_unpublished_card_page_is_not_found(self):
        self.card.status = Card.Status.DRAFT
        self.card.save(update_fields=["status"])
        self.assertEqual(self.client.get("/c/public-profile/").status_code, 404)

    def test_archived_card_page_is_not_found(self):
        self.card.is_archived = True
        self.card.save(update_fields=["is_archived"])
        self.assertEqual(self.client.get("/c/public-profile/").status_code, 404)

    def test_inactive_organization_card_page_is_not_found(self):
        self.organization.is_active = False
        self.organization.save(update_fields=["is_active"])
        self.assertEqual(self.client.get("/c/public-profile/").status_code, 404)

    def test_public_page_escapes_user_supplied_markup(self):
        response = self.client.get("/c/public-profile/")
        self.assertNotContains(response, "<script>alert('xss')</script>")
        self.assertContains(response, "&lt;script&gt;")


class CustomerDashboardPageTests(TestCase):
    def test_dashboard_page_sets_csrf_cookie(self):
        response = self.client.get("/dashboard/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("csrftoken", response.cookies)
        self.assertContains(response, 'id="loginForm"')
        self.assertContains(response, 'id="workspace"')
        self.assertContains(response, 'id="membersPanel"')
        self.assertContains(response, 'id="memberList"')
        self.assertContains(response, 'نسخ رابط NFC')
        self.assertContains(response, 'تنزيل QR')
        self.assertContains(response, 'تنزيل vCard')
        self.assertContains(response, 'إدارة الصلاحيات')

    def test_dashboard_page_is_available_after_login(self):
        user = User.objects.create_user(email="dashboard@example.com", password="Strong-pass-123")
        self.client.force_login(user)
        self.assertEqual(self.client.get("/dashboard/").status_code, 200)


from django.utils import timezone
from apps.cards.models import CardDailyMetric
from apps.platform.models import AuditLog


@override_settings(CARD_PUBLIC_BASE_URL="https://cards.example.test/c/")
class CardAnalyticsAndAuditTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(email="analytics-owner@example.com", password="Strong-pass-123")
        self.viewer = User.objects.create_user(email="analytics-viewer@example.com", password="Strong-pass-123")
        self.organization = Organization.objects.create(name="Analytics Org", slug="analytics-org")
        Membership.objects.create(organization=self.organization, user=self.owner, role=Membership.Role.OWNER)
        Membership.objects.create(organization=self.organization, user=self.viewer, role=Membership.Role.VIEWER)
        self.card = Card.objects.create(
            organization=self.organization, title="Analytics Card", slug="analytics-card",
            status=Card.Status.PUBLISHED, display_name="Analytics Contact",
        )
        CardTheme.objects.create(card=self.card)

    def test_public_page_qr_and_vcard_requests_increment_daily_metrics(self):
        self.client.get("/c/analytics-card/")
        self.client.get("/api/v1/cards/public/cards/analytics-card/qr.svg")
        self.client.get("/api/v1/cards/public/cards/analytics-card/vcard/")
        metric = CardDailyMetric.objects.get(card=self.card)
        self.assertEqual(metric.page_views, 1)
        self.assertEqual(metric.qr_requests, 1)
        self.assertEqual(metric.vcard_downloads, 1)

    def test_organization_analytics_are_scoped_to_membership(self):
        CardDailyMetric.objects.create(
            card=self.card, metric_date=timezone.localdate(),
            page_views=8, qr_requests=3, vcard_downloads=2,
        )
        api = APIClient()
        api.force_authenticate(self.viewer)
        response = api.get(f"/api/v1/cards/organizations/{self.organization.id}/analytics/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["totals"], {"views": 8, "qr_requests": 3, "vcard_downloads": 2})
        self.assertEqual(len(response.data["cards"]), 1)

    def test_cross_tenant_analytics_returns_not_found(self):
        other = Organization.objects.create(name="Other Analytics", slug="other-analytics")
        api = APIClient()
        api.force_authenticate(self.viewer)
        self.assertEqual(api.get(f"/api/v1/cards/organizations/{other.id}/analytics/").status_code, 404)

    def test_owner_can_read_organization_audit_log_but_viewer_cannot(self):
        AuditLog.objects.create(
            actor=self.owner, organization=self.organization,
            action="card.created", target_type="card", target_id=str(self.card.id),
        )
        api = APIClient()
        api.force_authenticate(self.owner)
        self.assertEqual(api.get(f"/api/v1/cards/organizations/{self.organization.id}/audit/").status_code, 200)
        api.force_authenticate(self.viewer)
        self.assertEqual(api.get(f"/api/v1/cards/organizations/{self.organization.id}/audit/").status_code, 403)

    def test_card_create_and_archive_write_audit_events(self):
        api = APIClient()
        api.force_authenticate(self.owner)
        response = api.post(
            f"/api/v1/cards/organizations/{self.organization.id}/cards/",
            {"title": "Audit Card", "slug": "audit-card", "display_name": "Audit Contact"},
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        created = Card.objects.get(slug="audit-card")
        self.assertTrue(AuditLog.objects.filter(action="card.created", target_id=str(created.id)).exists())
        api.delete(f"/api/v1/cards/organizations/{self.organization.id}/cards/{created.id}/")
        self.assertTrue(AuditLog.objects.filter(action="card.archived", target_id=str(created.id)).exists())


@override_settings(REST_FRAMEWORK={
    "DEFAULT_AUTHENTICATION_CLASSES": ["rest_framework.authentication.SessionAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_THROTTLE_CLASSES": ["rest_framework.throttling.AnonRateThrottle"],
    "DEFAULT_THROTTLE_RATES": {"anon": "2/hour"},
})
class PublicCardAnonymousRateLimitTests(TestCase):
    def setUp(self):
        cache.clear()
        self.organization = Organization.objects.create(
            name="Rate Limit Clinic", slug="rate-limit-clinic"
        )
        self.card = Card.objects.create(
            organization=self.organization,
            title="Public Rate Limit Card",
            slug="public-rate-limit-card",
            display_name="Rate Limited Contact",
            status=Card.Status.PUBLISHED,
        )

    def test_public_card_page_has_a_bounded_anonymous_request_rate(self):
        first = self.client.get("/c/public-rate-limit-card/")
        second = self.client.get("/c/public-rate-limit-card/")
        third = self.client.get("/c/public-rate-limit-card/")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(third.status_code, 429)
