from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.organizations.access import get_active_membership_or_404
from apps.organizations.models import Membership

from .models import Card, CardLink, CardTheme
from .serializers import CardLinkSerializer, CardSerializer, CardThemeSerializer, PublicCardSerializer


WRITE_ROLES = [Membership.Role.OWNER, Membership.Role.ADMIN, Membership.Role.EDITOR]


def _membership(request, organization_id, *, write=False):
    return get_active_membership_or_404(
        user=request.user,
        organization_id=organization_id,
        roles=WRITE_ROLES if write else None,
    )


def _get_card(organization_id, card_id):
    return get_object_or_404(
        Card.objects.filter(
            organization_id=organization_id,
            organization__is_active=True,
            is_archived=False,
        ),
        id=card_id,
    )


class OrganizationCardListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, organization_id):
        _membership(request, organization_id)
        cards = Card.objects.filter(
            organization_id=organization_id,
            organization__is_active=True,
            is_archived=False,
        ).prefetch_related("links").select_related("theme")
        return Response(CardSerializer(cards, many=True).data)

    def post(self, request, organization_id):
        membership = _membership(request, organization_id, write=True)
        serializer = CardSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            card = serializer.save(organization=membership.organization)
        except IntegrityError:
            return Response({"slug": ["This public card URL is already in use."]}, status=400)
        CardTheme.objects.create(card=card)
        return Response(CardSerializer(card).data, status=status.HTTP_201_CREATED)


class OrganizationCardDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, organization_id, card_id):
        _membership(request, organization_id)
        card = _get_card(organization_id, card_id)
        return Response(CardSerializer(card).data)

    def patch(self, request, organization_id, card_id):
        _membership(request, organization_id, write=True)
        card = _get_card(organization_id, card_id)
        serializer = CardSerializer(card, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            serializer.save()
        except IntegrityError:
            return Response({"slug": ["This public card URL is already in use."]}, status=400)
        return Response(CardSerializer(card).data)

    def delete(self, request, organization_id, card_id):
        _membership(request, organization_id, write=True)
        card = _get_card(organization_id, card_id)
        card.is_archived = True
        card.save(update_fields=["is_archived", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class CardLinkListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, organization_id, card_id):
        _membership(request, organization_id)
        card = _get_card(organization_id, card_id)
        links = card.links.filter(is_active=True)
        return Response(CardLinkSerializer(links, many=True).data)

    def post(self, request, organization_id, card_id):
        _membership(request, organization_id, write=True)
        card = _get_card(organization_id, card_id)
        serializer = CardLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            link = serializer.save(card=card)
        except IntegrityError:
            return Response({"url": ["This link is already attached to the card."]}, status=400)
        return Response(CardLinkSerializer(link).data, status=status.HTTP_201_CREATED)


class CardLinkDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def _get_link(self, organization_id, card_id, link_id):
        card = _get_card(organization_id, card_id)
        return get_object_or_404(card.links.all(), id=link_id)

    def patch(self, request, organization_id, card_id, link_id):
        _membership(request, organization_id, write=True)
        link = self._get_link(organization_id, card_id, link_id)
        serializer = CardLinkSerializer(link, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        try:
            serializer.save()
        except IntegrityError:
            return Response({"url": ["This link is already attached to the card."]}, status=400)
        return Response(CardLinkSerializer(link).data)

    def delete(self, request, organization_id, card_id, link_id):
        _membership(request, organization_id, write=True)
        link = self._get_link(organization_id, card_id, link_id)
        link.is_active = False
        link.save(update_fields=["is_active"])
        return Response(status=status.HTTP_204_NO_CONTENT)


class CardThemeView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, organization_id, card_id):
        _membership(request, organization_id)
        card = _get_card(organization_id, card_id)
        theme, _ = CardTheme.objects.get_or_create(card=card)
        return Response(CardThemeSerializer(theme).data)

    def patch(self, request, organization_id, card_id):
        _membership(request, organization_id, write=True)
        card = _get_card(organization_id, card_id)
        theme, _ = CardTheme.objects.get_or_create(card=card)
        serializer = CardThemeSerializer(theme, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(CardThemeSerializer(theme).data)


class PublicCardView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request, slug):
        card = get_object_or_404(
            Card.objects.filter(
                slug=slug,
                status=Card.Status.PUBLISHED,
                is_archived=False,
                organization__is_active=True,
            ).select_related("organization", "theme").prefetch_related("links")
        )
        return Response(PublicCardSerializer(card).data)
