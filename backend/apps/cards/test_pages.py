from django.test import SimpleTestCase
from django.urls import reverse


class CardPageTests(SimpleTestCase):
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
