from django.db.models import Count, Q
from django.http import FileResponse, HttpResponse
from django.shortcuts import get_object_or_404
from django.utils.text import slugify
from rest_framework import status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

import qrcode
from qrcode.constants import ERROR_CORRECT_M
from qrcode.image.svg import SvgPathImage

from apps.organizations.permissions import (
    TenantAdminPermission,
    TenantEditorPermission,
    TenantMembershipPermission,
)
from .models import Card, CardEvent, CardLink
from .public import get_public_card_or_404
from .serializers import CardLinkSerializer, CardSerializer, PublicCardSerializer, validate_card_link_target


VALID_SOURCES = {choice for choice, _label in CardEvent.Source.choices}
BOT_MARKERS = ("bot", "crawler", "spider", "slurp", "headless", "facebookexternalhit", "preview")


def event_source(request):
    source = request.query_params.get("src", "direct")
    return source if source in VALID_SOURCES else CardEvent.Source.UNKNOWN


def is_probable_bot(request):
    user_agent = request.META.get("HTTP_USER_AGENT", "").lower()
    return any(marker in user_agent for marker in BOT_MARKERS)


def record_event(card, event_type, source, link=None, action=""):
    CardEvent.objects.create(
        tenant_id=card.tenant_id,
        card=card,
        link=link,
        event_type=event_type,
        source=source,
        action=action,
    )


class TenantCardListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [TenantEditorPermission()]
        return [TenantMembershipPermission()]

    def get(self, request, tenant_slug):
        tenant = self.tenant_membership.tenant
        cards = Card.objects.filter(tenant=tenant).prefetch_related("links")
        return Response(CardSerializer(cards, many=True).data)

    def post(self, request, tenant_slug):
        tenant = self.tenant_membership.tenant
        serializer = CardSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        card = serializer.save(tenant=tenant)
        return Response(CardSerializer(card).data, status=status.HTTP_201_CREATED)


class TenantCardDetailView(APIView):
    def get_permissions(self):
        if self.request.method in ("PUT", "PATCH"):
            return [TenantEditorPermission()]
        if self.request.method == "DELETE":
            return [TenantAdminPermission()]
        return [TenantMembershipPermission()]

    def get_card(self, tenant_slug, card_id):
        tenant = self.tenant_membership.tenant
        return get_object_or_404(
            Card.objects.filter(tenant=tenant).prefetch_related("links"),
            pk=card_id,
        )

    def get(self, request, tenant_slug, card_id):
        return Response(CardSerializer(self.get_card(tenant_slug, card_id)).data)

    def put(self, request, tenant_slug, card_id):
        return self._update(request, tenant_slug, card_id, partial=False)

    def patch(self, request, tenant_slug, card_id):
        return self._update(request, tenant_slug, card_id, partial=True)

    def _update(self, request, tenant_slug, card_id, partial):
        card = self.get_card(tenant_slug, card_id)
        serializer = CardSerializer(
            card, data=request.data, partial=partial, context={"request": request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(CardSerializer(card).data)

    def delete(self, request, tenant_slug, card_id):
        self.get_card(tenant_slug, card_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class TenantCardLinkListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [TenantEditorPermission()]
        return [TenantMembershipPermission()]

    def get_card(self, tenant_slug, card_id):
        return get_object_or_404(
            Card.objects.filter(tenant=self.tenant_membership.tenant),
            pk=card_id,
        )

    def get(self, request, tenant_slug, card_id):
        card = self.get_card(tenant_slug, card_id)
        links = card.links.all()
        return Response(CardLinkSerializer(links, many=True).data)

    def post(self, request, tenant_slug, card_id):
        card = self.get_card(tenant_slug, card_id)
        serializer = CardLinkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        link = serializer.save(card=card)
        return Response(CardLinkSerializer(link).data, status=status.HTTP_201_CREATED)


class TenantCardLinkDetailView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [TenantMembershipPermission()]
        return [TenantEditorPermission()]

    def get_link(self, tenant_slug, card_id, link_id):
        return get_object_or_404(
            CardLink.objects.select_related("card").filter(
                card__tenant=self.tenant_membership.tenant,
                card_id=card_id,
            ),
            pk=link_id,
        )

    def get(self, request, tenant_slug, card_id, link_id):
        link = self.get_link(tenant_slug, card_id, link_id)
        return Response(CardLinkSerializer(link).data)

    def patch(self, request, tenant_slug, card_id, link_id):
        link = self.get_link(tenant_slug, card_id, link_id)
        serializer = CardLinkSerializer(link, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(CardLinkSerializer(link).data)

    def put(self, request, tenant_slug, card_id, link_id):
        link = self.get_link(tenant_slug, card_id, link_id)
        serializer = CardLinkSerializer(link, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(CardLinkSerializer(link).data)

    def delete(self, request, tenant_slug, card_id, link_id):
        self.get_link(tenant_slug, card_id, link_id).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PublicCardDetailView(APIView):
    authentication_classes = []
    permission_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public_card"

    def get(self, request, slug):
        card = get_public_card_or_404(slug)
        if not is_probable_bot(request):
            record_event(card, CardEvent.EventType.VIEW, event_source(request))
        return Response(PublicCardSerializer(card, context={"request": request}).data)


class PublicCardLinkClickView(APIView):
    authentication_classes = []
    permission_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public_card"

    def get(self, request, slug, link_id):
        card = get_public_card_or_404(slug)
        link = get_object_or_404(
            CardLink.objects.filter(card=card, is_visible=True),
            pk=link_id,
        )
        if not is_probable_bot(request):
            record_event(card, CardEvent.EventType.CLICK, event_source(request), link=link)
        # Revalidate the stored destination and never accept a caller-supplied redirect URL.
        validate_card_link_target(link.kind, link.url)
        response = HttpResponse(status=302)
        response["Location"] = link.url
        return response


class PublicCardActionClickView(APIView):
    authentication_classes = []
    permission_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public_card"

    def get(self, request, slug, action):
        card = get_public_card_or_404(slug)
        destinations = {
            "phone": f"tel:{card.phone}" if card.phone else "",
            "email": f"mailto:{card.email}" if card.email else "",
            "website": card.website or "",
            "whatsapp": f"https://wa.me/{card.whatsapp_phone}" if card.whatsapp_phone else "",
        }
        if action not in destinations or not destinations[action]:
            from django.http import Http404
            raise Http404
        if not is_probable_bot(request):
            record_event(
                card,
                CardEvent.EventType.CLICK,
                event_source(request),
                action=action,
            )
        response = HttpResponse(status=302)
        response["Location"] = destinations[action]
        return response


class PublicCardAssetView(APIView):
    authentication_classes = []
    permission_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public_card"

    def get_card(self, slug):
        return get_public_card_or_404(slug)

    def get(self, request, slug, asset):
        card = self.get_card(slug)
        public_url = request.build_absolute_uri(f"/c/{card.slug}/")

        if asset == "qr":
            qr = qrcode.QRCode(
                version=None,
                error_correction=ERROR_CORRECT_M,
                box_size=8,
                border=4,
            )
            qr.add_data(f"{public_url}?src=qr")
            qr.make(fit=True)
            image = qr.make_image(
                image_factory=SvgPathImage,
                fill_color="#111111",
                back_color="#ffffff",
            )
            return HttpResponse(image.to_string(encoding="utf-8"), content_type="image/svg+xml")

        if asset == "vcard" and not is_probable_bot(request):
            record_event(card, CardEvent.EventType.CLICK, event_source(request), action=CardEvent.Action.VCARD)

        def escape_vcard(value):
            return (
                str(value or "")
                .replace("\\", "\\\\")
                .replace("\n", "\\n")
                .replace(";", "\\;")
                .replace(",", "\\,")
            )

        lines = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            f"FN:{escape_vcard(card.display_name)}",
        ]
        if card.job_title:
            lines.append(f"TITLE:{escape_vcard(card.job_title)}")
        if card.company:
            lines.append(f"ORG:{escape_vcard(card.company)}")
        if card.phone:
            lines.append(f"TEL;TYPE=CELL:{escape_vcard(card.phone)}")
        if card.email:
            lines.append(f"EMAIL;TYPE=INTERNET:{escape_vcard(card.email)}")
        if card.website:
            lines.append(f"URL:{escape_vcard(card.website)}")
        if card.location:
            lines.append(f"NOTE:{escape_vcard(card.location)}")
        lines.extend([f"URL:{escape_vcard(public_url)}", "END:VCARD", ""])
        response = HttpResponse("\r\n".join(lines), content_type="text/vcard; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="{slugify(card.slug) or "contact"}.vcf"'
        return response


class PublicCardPhotoView(APIView):
    authentication_classes = []
    permission_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public_card"

    def get(self, request, slug):
        card = get_public_card_or_404(slug)
        if not card.profile_image:
            from django.http import Http404
            raise Http404
        suffix = card.profile_image.name.lower().rsplit(".", 1)[-1]
        content_type = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "webp": "image/webp",
        }.get(suffix, "application/octet-stream")
        response = FileResponse(card.profile_image.open("rb"), content_type=content_type)
        response["Content-Disposition"] = "inline"
        response["X-Content-Type-Options"] = "nosniff"
        return response


class TenantCardPhotoView(APIView):
    permission_classes = [TenantMembershipPermission]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public_card"

    def get(self, request, tenant_slug, card_id):
        card = get_object_or_404(
            Card.objects.filter(tenant=self.tenant_membership.tenant),
            pk=card_id,
        )
        if not card.profile_image:
            from django.http import Http404
            raise Http404
        suffix = card.profile_image.name.lower().rsplit(".", 1)[-1]
        content_type = {
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "png": "image/png",
            "webp": "image/webp",
        }.get(suffix, "application/octet-stream")
        response = FileResponse(card.profile_image.open("rb"), content_type=content_type)
        response["Content-Disposition"] = "inline"
        response["X-Content-Type-Options"] = "nosniff"
        return response


class TenantAnalyticsView(APIView):
    permission_classes = [TenantMembershipPermission]

    def get(self, request, tenant_slug):
        tenant = self.tenant_membership.tenant
        events = CardEvent.objects.filter(tenant=tenant, card__tenant=tenant)
        views = events.filter(event_type=CardEvent.EventType.VIEW)
        clicks = events.filter(event_type=CardEvent.EventType.CLICK)

        cards = Card.objects.filter(tenant=tenant).annotate(
            views_count=Count(
                "analytics_events",
                filter=Q(analytics_events__event_type=CardEvent.EventType.VIEW),
            ),
            clicks_count=Count(
                "analytics_events",
                filter=Q(analytics_events__event_type=CardEvent.EventType.CLICK),
            ),
        ).order_by("-views_count", "display_name")

        links = CardLink.objects.filter(card__tenant=tenant).annotate(
            clicks_count=Count(
                "analytics_events",
                filter=Q(analytics_events__event_type=CardEvent.EventType.CLICK),
            )
        ).filter(clicks_count__gt=0).select_related("card").order_by("-clicks_count", "label")

        return Response({
            "total_views": views.count(),
            "total_clicks": clicks.count(),
            "views_by_source": [
                {"source": item["source"], "count": item["total"]}
                for item in views.values("source").annotate(total=Count("id")).order_by("source")
            ],
            "clicks_by_source": [
                {"source": item["source"], "count": item["total"]}
                for item in clicks.values("source").annotate(total=Count("id")).order_by("source")
            ],
            "clicks_by_action": [
                {"action": item["action"], "count": item["total"]}
                for item in clicks.exclude(action="").values("action").annotate(total=Count("id")).order_by("action")
            ],
            "cards": [
                {
                    "slug": card.slug,
                    "display_name": card.display_name,
                    "views": card.views_count,
                    "clicks": card.clicks_count,
                }
                for card in cards
            ],
            "links": [
                {
                    "card_slug": link.card.slug,
                    "card_name": link.card.display_name,
                    "label": link.label,
                    "clicks": link.clicks_count,
                }
                for link in links
            ],
        })
