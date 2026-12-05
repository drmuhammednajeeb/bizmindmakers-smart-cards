from django.conf import settings
from django.db import IntegrityError
from django.http import HttpResponse
from django.shortcuts import render
from django.shortcuts import get_object_or_404
import qrcode
from qrcode.image.svg import SvgPathImage
from rest_framework import permissions, status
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



def _get_published_card(slug):
    return get_object_or_404(
        Card.objects.filter(
            slug=slug,
            status=Card.Status.PUBLISHED,
            is_archived=False,
            organization__is_active=True,
        ).select_related("organization", "theme").prefetch_related("links")
    )


def _escape_vcard(value):
    text = str(value or "")
    return (
        text.replace("\\", "\\\\")
        .replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\n", "\\n")
        .replace(";", "\\;")
        .replace(",", "\\,")
    )


def _fold_vcard_line(line, limit=75):
    chunks = []
    current = ""
    current_bytes = 0
    for character in line:
        character_bytes = len(character.encode("utf-8"))
        if current and current_bytes + character_bytes > limit:
            chunks.append(current)
            current = " " + character
            current_bytes = 1 + character_bytes
        else:
            current += character
            current_bytes += character_bytes
    chunks.append(current)
    return "\r\n".join(chunks)


class PublicCardView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request, slug):
        card = _get_published_card(slug)
        return Response(PublicCardSerializer(card).data)


class PublicCardQrView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request, slug):
        card = _get_published_card(slug)
        public_url = f"{settings.CARD_PUBLIC_BASE_URL}/{card.slug}/"
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=6,
            border=4,
        )
        qr.add_data(public_url)
        qr.make(fit=True)
        image = qr.make_image(image_factory=SvgPathImage)
        return HttpResponse(image.to_string(), content_type="image/svg+xml")


class PublicCardVCardView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request, slug):
        card = _get_published_card(slug)
        lines = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            f"UID:urn:uuid:{card.id}",
            f"N:;{_escape_vcard(card.display_name)};;;",
            f"FN:{_escape_vcard(card.display_name)}",
        ]
        if card.job_title:
            lines.append(f"TITLE:{_escape_vcard(card.job_title)}")
        if card.company:
            lines.append(f"ORG:{_escape_vcard(card.company)}")
        if card.show_email and card.email:
            lines.append(f"EMAIL;TYPE=INTERNET:{_escape_vcard(card.email)}")
        if card.show_phone:
            if card.phone:
                lines.append(f"TEL;TYPE=CELL:{_escape_vcard(card.phone)}")
            if card.whatsapp and card.whatsapp != card.phone:
                lines.append(f"TEL;TYPE=CELL:{_escape_vcard(card.whatsapp)}")
        if card.website:
            lines.append(f"URL:{_escape_vcard(card.website)}")
        if card.show_address and (card.address or card.city or card.country):
            lines.append(
                "ADR;TYPE=WORK:;;"
                f"{_escape_vcard(card.address)};"
                f"{_escape_vcard(card.city)};;;"
                f"{_escape_vcard(card.country)}"
            )
        if card.bio:
            lines.append(f"NOTE:{_escape_vcard(card.bio)}")
        lines.append("END:VCARD")
        body = "\r\n".join(_fold_vcard_line(line) for line in lines) + "\r\n"
        response = HttpResponse(body, content_type="text/vcard; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="{card.slug}.vcf"'
        return response



class PublicCardPageView(APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request, slug):
        card = _get_published_card(slug)
        theme = getattr(card, "theme", None)
        context = {
            "card": card,
            "theme": theme,
            "links": card.links.filter(is_active=True),
            "public_url": f"{settings.CARD_PUBLIC_BASE_URL}/{card.slug}/",
            "qr_url": f"/api/v1/cards/public/cards/{card.slug}/qr.svg",
            "vcard_url": f"/api/v1/cards/public/cards/{card.slug}/vcard/",
        }
        return render(request, "cards/public_card.html", context)


from django.views.decorators.csrf import ensure_csrf_cookie


@ensure_csrf_cookie
def customer_dashboard_page(request):
    return render(request, "cards/customer_dashboard.html")
