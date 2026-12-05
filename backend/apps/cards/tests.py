from django.http import Http404
from django.test import TestCase

from apps.accounts.models import User
from apps.cards.models import Card
from apps.cards.public import get_public_card_or_404
from apps.organizations.models import Membership, Tenant


class PublicCardLookupTests(TestCase):
    def setUp(self):
        user = User.objects.create_user(email="owner@example.test", password="test-password-123")
        self.tenant = Tenant.objects.create(name="Public Workspace", slug="public-workspace")
        Membership.objects.create(tenant=self.tenant, user=user, role=Membership.Role.OWNER)
        self.card = Card.objects.create(
            tenant=self.tenant,
            slug="public-profile",
            display_name="Demo Profile",
            status=Card.Status.PUBLISHED,
        )

    def test_published_card_in_active_tenant_is_resolvable(self):
        self.assertEqual(get_public_card_or_404("public-profile").id, self.card.id)

    def test_draft_card_is_not_public(self):
        self.card.status = Card.Status.DRAFT
        self.card.save(update_fields=["status"])
        with self.assertRaises(Http404):
            get_public_card_or_404("public-profile")

    def test_disabled_card_is_not_public(self):
        self.card.status = Card.Status.DISABLED
        self.card.save(update_fields=["status"])
        with self.assertRaises(Http404):
            get_public_card_or_404("public-profile")

    def test_inactive_tenant_card_is_not_public(self):
        self.tenant.is_active = False
        self.tenant.save(update_fields=["is_active"])
        with self.assertRaises(Http404):
            get_public_card_or_404("public-profile")
