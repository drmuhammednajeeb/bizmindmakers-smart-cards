import hashlib
import secrets
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.http import Http404
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Invitation, Membership, MembershipAuditEvent
from .permissions import TenantAdminPermission, TenantMembershipPermission
from .serializers import (
    ChangeMembershipRoleSerializer,
    CreateInvitationSerializer,
    InvitationSummarySerializer,
    MembershipSummarySerializer,
    TenantSummarySerializer,
)

User = get_user_model()
INVITATION_TTL = timedelta(days=7)


def _audit(*, tenant, actor, action, target_user=None, details=None):
    MembershipAuditEvent.objects.create(
        tenant=tenant, actor=actor, target_user=target_user,
        action=action, details=details or {},
    )


class TenantDetailView(APIView):
    permission_classes = [TenantMembershipPermission]

    def get(self, request, tenant_slug):
        membership = self.tenant_membership
        return Response(TenantSummarySerializer(
            membership.tenant, context={"membership": membership},
        ).data)


class TenantMemberListView(APIView):
    permission_classes = [TenantMembershipPermission]

    def get(self, request, tenant_slug):
        members = Membership.objects.filter(
            tenant=self.tenant_membership.tenant
        ).select_related("user").order_by("created_at")
        return Response(MembershipSummarySerializer(members, many=True).data)


class TenantInvitationListCreateView(APIView):
    def get_permissions(self):
        return [TenantAdminPermission() if self.request.method == "POST" else TenantMembershipPermission()]

    def get(self, request, tenant_slug):
        invitations = Invitation.objects.filter(
            tenant=self.tenant_membership.tenant,
            accepted_at__isnull=True, revoked_at__isnull=True,
            expires_at__gt=timezone.now(),
        ).select_related("invited_by")
        return Response(InvitationSummarySerializer(invitations, many=True).data)

    def post(self, request, tenant_slug):
        tenant = self.tenant_membership.tenant
        serializer = CreateInvitationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email, role = serializer.validated_data["email"], serializer.validated_data["role"]
        if role == Membership.Role.ADMIN and self.tenant_membership.role != Membership.Role.OWNER:
            raise Http404
        if User.objects.filter(
            email__iexact=email, tenant_memberships__tenant=tenant,
            tenant_memberships__is_active=True,
        ).exists():
            return Response({"detail": "هذا المستخدم عضو بالفعل في مساحة العمل."}, status=status.HTTP_409_CONFLICT)

        raw_token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        now = timezone.now()
        with transaction.atomic():
            Invitation.objects.filter(
                tenant=tenant, email__iexact=email,
                accepted_at__isnull=True, revoked_at__isnull=True,
            ).update(revoked_at=now)
            invitation = Invitation.objects.create(
                tenant=tenant, email=email, role=role, token_hash=token_hash,
                invited_by=request.user, expires_at=now + INVITATION_TTL,
            )
            _audit(tenant=tenant, actor=request.user, action="invitation.created",
                   details={"email": email, "role": role, "invitation_id": invitation.id})
        data = InvitationSummarySerializer(invitation).data
        data["token"] = raw_token  # returned once; only its SHA-256 digest is stored
        return Response(data, status=status.HTTP_201_CREATED)


class AcceptInvitationView(APIView):
    permission_classes = []

    def post(self, request):
        if not request.user.is_authenticated:
            raise Http404
        raw_token = str(request.data.get("token", "")).strip()
        if not raw_token or len(raw_token) > 256:
            raise Http404
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        now = timezone.now()
        with transaction.atomic():
            try:
                invitation = Invitation.objects.select_for_update().select_related("tenant").get(token_hash=token_hash)
            except Invitation.DoesNotExist as exc:
                raise Http404 from exc
            if (
                invitation.accepted_at is not None or invitation.revoked_at is not None
                or invitation.expires_at <= now or not invitation.tenant.is_active
                or request.user.email.strip().lower() != invitation.email.strip().lower()
            ):
                raise Http404
            membership, created = Membership.objects.get_or_create(
                tenant=invitation.tenant, user=request.user,
                defaults={"role": invitation.role, "is_active": True},
            )
            if not created:
                if membership.is_active:
                    raise Http404
                membership.role = invitation.role
                membership.is_active = True
                membership.save(update_fields=["role", "is_active"])
            invitation.accepted_at = now
            invitation.save(update_fields=["accepted_at"])
            _audit(tenant=invitation.tenant, actor=request.user, target_user=request.user,
                   action="invitation.accepted",
                   details={"invitation_id": invitation.id, "role": membership.role})
        return Response({
            "detail": "تم قبول الدعوة بنجاح.",
            "tenant": {"name": invitation.tenant.name, "slug": invitation.tenant.slug, "role": membership.role},
        })


class TenantInvitationRevokeView(APIView):
    permission_classes = [TenantAdminPermission]

    def post(self, request, tenant_slug, invitation_id):
        tenant = self.tenant_membership.tenant
        invitation = Invitation.objects.filter(
            tenant=tenant, pk=invitation_id,
            accepted_at__isnull=True, revoked_at__isnull=True,
        ).first()
        if invitation is None:
            raise Http404
        invitation.revoked_at = timezone.now()
        invitation.save(update_fields=["revoked_at"])
        _audit(tenant=tenant, actor=request.user, action="invitation.revoked",
               details={"invitation_id": invitation.id})
        return Response(status=status.HTTP_204_NO_CONTENT)


class TenantMembershipDetailView(APIView):
    def get_permissions(self):
        if self.request.method in ("PATCH", "DELETE"):
            return [TenantAdminPermission()]
        return [TenantMembershipPermission()]

    def patch(self, request, tenant_slug, membership_id):
        tenant = self.tenant_membership.tenant
        serializer = ChangeMembershipRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        target_role = serializer.validated_data["role"]
        actor_role = self.tenant_membership.role
        if target_role == Membership.Role.ADMIN and actor_role != Membership.Role.OWNER:
            raise Http404
        with transaction.atomic():
            membership = Membership.objects.select_for_update().select_related("user").filter(
                tenant=tenant, pk=membership_id,
            ).first()
            if membership is None or membership.role == Membership.Role.OWNER:
                raise Http404
            if actor_role != Membership.Role.OWNER and membership.role == Membership.Role.ADMIN:
                raise Http404
            old_role = membership.role
            membership.role = target_role
            membership.save(update_fields=["role"])
            _audit(tenant=tenant, actor=request.user, target_user=membership.user,
                   action="membership.role_changed",
                   details={"membership_id": membership.id, "from": old_role, "to": target_role})
        return Response(MembershipSummarySerializer(membership).data)

    def delete(self, request, tenant_slug, membership_id):
        tenant = self.tenant_membership.tenant
        with transaction.atomic():
            type(tenant).objects.select_for_update().get(pk=tenant.pk)
            membership = Membership.objects.select_for_update().select_related("user").filter(
                tenant=tenant, pk=membership_id,
            ).first()
            if membership is None or membership.role == Membership.Role.OWNER or not membership.is_active:
                raise Http404
            if self.tenant_membership.role != Membership.Role.OWNER and membership.role == Membership.Role.ADMIN:
                raise Http404
            membership.is_active = False
            membership.save(update_fields=["is_active"])
            _audit(tenant=tenant, actor=request.user, target_user=membership.user,
                   action="membership.deactivated",
                   details={"membership_id": membership.id, "role": membership.role})
        return Response(status=status.HTTP_204_NO_CONTENT)
