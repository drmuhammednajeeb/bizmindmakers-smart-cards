from django.conf import settings
from django.test import SimpleTestCase, override_settings
from django.urls import reverse


TEST_STORAGES = {
    **settings.STORAGES,
    "staticfiles": {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    },
}


@override_settings(STORAGES=TEST_STORAGES)
class CardPageTests(SimpleTestCase):
    def test_home_page_renders_landing_and_account_entry(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "BIZMINDMAKERS SMART CARDS")
        self.assertContains(response, 'id="homeForm"')
        self.assertContains(response, "home.js")

    def test_workspace_page_renders_for_tenant_slug(self):
        response = self.client.get(reverse("workspace-page", kwargs={"tenant_slug": "demo-team"}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-tenant="demo-team"')
        self.assertContains(response, "workspace.js")

    def test_public_card_page_renders_for_slug(self):
        response = self.client.get(reverse("public-card-page", kwargs={"slug": "demo-card"}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-slug="demo-card"')
        self.assertContains(response, "public-card.js")
