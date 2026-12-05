from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib.admin.views.decorators import staff_member_required
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cards.models import Card
from .audit import record_audit
from apps.organizations.models import Membership, Organization

User = get_user_model()


class PlatformOverviewView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        return Response({
            "users": User.objects.count(),
            "active_users": User.objects.filter(is_active=True).count(),
            "verified_users": User.objects.filter(email_verified_at__isnull=False).count(),
            "organizations": Organization.objects.count(),
            "active_organizations": Organization.objects.filter(is_active=True).count(),
            "cards": Card.objects.filter(is_archived=False).count(),
            "published_cards": Card.objects.filter(is_archived=False, status=Card.Status.PUBLISHED).count(),
        })


class PlatformOrganizationListView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        rows = Organization.objects.annotate(
            active_members=Count("memberships", filter=Q(memberships__is_active=True), distinct=True),
            active_cards=Count("cards", filter=Q(cards__is_archived=False), distinct=True),
        ).order_by("-created_at")[:100]
        return Response([{
            "id": str(o.id), "name": o.name, "slug": o.slug,
            "is_active": o.is_active, "active_members": o.active_members,
            "active_cards": o.active_cards, "created_at": o.created_at,
        } for o in rows])


class PlatformOrganizationStatusView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, organization_id):
        organization = get_object_or_404(Organization, id=organization_id)
        value = request.data.get("is_active")
        if not isinstance(value, bool):
            return Response({"is_active": ["A boolean value is required."]}, status=400)
        organization.is_active = value
        organization.save(update_fields=["is_active", "updated_at"])
        record_audit(actor=request.user, organization=organization, action="organization.status_changed",
                     target_type="organization", target_id=organization.id, metadata={"is_active": value})
        return Response({"id": str(organization.id), "is_active": organization.is_active})


class PlatformUserListView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        users = User.objects.order_by("-date_joined")[:100]
        return Response([{
            "id": user.pk, "email": user.email, "display_name": user.display_name,
            "is_active": user.is_active, "is_staff": user.is_staff,
            "email_verified": user.email_verified_at is not None,
            "created_at": user.created_at,
        } for user in users])


class PlatformUserStatusView(APIView):
    permission_classes = [permissions.IsAdminUser]

    @transaction.atomic
    def patch(self, request, user_id):
        # Lock active staff rows in a stable order so concurrent requests cannot
        # deactivate the final staff/superuser accounts at the same time.
        active_staff_ids = list(
            User.objects.select_for_update()
            .filter(is_staff=True, is_active=True)
            .order_by("pk")
            .values_list("pk", flat=True)
        )
        user = get_object_or_404(User.objects.select_for_update(), pk=user_id)
        value = request.data.get("is_active")
        if not isinstance(value, bool):
            return Response({"is_active": ["A boolean value is required."]}, status=400)
        if user.pk == request.user.pk and not value:
            return Response({"detail": "You cannot deactivate your own account."}, status=400)
        if user.is_staff and user.is_active and not value:
            other_active_staff = [pk for pk in active_staff_ids if pk != user.pk]
            if not other_active_staff:
                return Response({"detail": "At least one active staff account must remain."}, status=400)
        if user.is_superuser and user.is_active and not value:
            other_superusers = User.objects.filter(
                is_superuser=True, is_active=True
            ).exclude(pk=user.pk).exists()
            if not other_superusers:
                return Response({"detail": "At least one active superuser must remain."}, status=400)
        user.is_active = value
        user.save(update_fields=["is_active"])
        record_audit(actor=request.user, action="user.status_changed", target_type="user",
                     target_id=user.pk, metadata={"is_active": value})
        return Response({"id": user.pk, "is_active": user.is_active})


class PlatformCardListView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        cards = Card.objects.filter(is_archived=False).select_related("organization").order_by("-created_at")[:100]
        return Response([{
            "id": str(card.id), "title": card.title, "display_name": card.display_name,
            "slug": card.slug, "status": card.status,
            "organization_id": str(card.organization_id), "organization": card.organization.name,
            "organization_active": card.organization.is_active,
            "created_at": card.created_at,
        } for card in cards])


class PlatformCardStatusView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, card_id):
        card = get_object_or_404(Card.objects.select_related("organization"), id=card_id, is_archived=False)
        value = request.data.get("status")
        if value not in Card.Status.values:
            return Response({"status": ["Invalid card status."]}, status=400)
        card.status = value
        card.save(update_fields=["status", "updated_at"])
        record_audit(actor=request.user, organization=card.organization, action="card.platform_status_changed",
                     target_type="card", target_id=card.id, metadata={"status": value})
        return Response({"id": str(card.id), "status": card.status})


@staff_member_required(login_url="/admin/login/")
@ensure_csrf_cookie
def platform_dashboard_page(request):
    return render(request, "platform/dashboard.html")



from .models import AuditLog


class PlatformAuditLogView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        events = AuditLog.objects.select_related("actor", "organization")[:200]
        return Response([{
            "action": event.action, "target_type": event.target_type, "target_id": event.target_id,
            "actor": event.actor.email if event.actor else None,
            "organization": event.organization.name if event.organization else None,
            "metadata": event.metadata, "created_at": event.created_at,
        } for event in events])
