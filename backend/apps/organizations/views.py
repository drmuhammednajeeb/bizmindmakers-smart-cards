import hashlib
import secrets
from datetime import timedelta
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import permissions
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle
from rest_framework.views import APIView

from apps.platform.audit import record_audit

from .access import get_accessible_organizations, get_active_membership_or_404
from .models import Membership, MembershipInvitation, Organization
from .serializers import (
    MembershipRoleUpdateSerializer,
    OrganizationUpdateSerializer,
    MembershipInvitationCreateSerializer,
    OrganizationCreateSerializer,
    OrganizationMemberSerializer,
    OrganizationSerializer,
)


class OrganizationListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        organizations = get_accessible_organizations(user=request.user)
        rows = []
        for organization in organizations:
            membership = organization.memberships.get(user=request.user, is_active=True)
            rows.append({**OrganizationSerializer(organization).data, "role": membership.role})
        return Response(rows)

    @transaction.atomic
    def post(self, request):
        serializer = OrganizationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        organization = serializer.save()
        Membership.objects.create(
            organization=organization,
            user=request.user,
            role=Membership.Role.OWNER,
        )
        record_audit(actor=request.user, organization=organization, action="organization.created",
                     target_type="organization", target_id=organization.id)
        data = OrganizationSerializer(organization).data
        data["role"] = Membership.Role.OWNER
        return Response(data, status=201)


class OrganizationDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, organization_id):
        membership = get_active_membership_or_404(
            user=request.user,
            organization_id=organization_id,
        )
        data = OrganizationSerializer(membership.organization).data
        data["role"] = membership.role
        return Response(data)

    def patch(self, request, organization_id):
        membership = get_active_membership_or_404(
            user=request.user,
            organization_id=organization_id,
            roles=[Membership.Role.OWNER],
        )
        serializer = OrganizationUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        organization = membership.organization
        organization.name = serializer.validated_data["name"]
        organization.save(update_fields=["name", "updated_at"])
        record_audit(
            actor=request.user,
            organization=organization,
            action="organization.profile_updated",
            target_type="organization",
            target_id=organization.id,
            metadata={"updated_fields": ["name"]},
        )
        data = OrganizationSerializer(organization).data
        data["role"] = membership.role
        return Response(data)


class OrganizationMembersView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, organization_id):
        get_active_membership_or_404(
            user=request.user,
            organization_id=organization_id,
            roles=[Membership.Role.OWNER, Membership.Role.ADMIN],
        )
        members = Membership.objects.filter(
            organization_id=organization_id,
            is_active=True,
            organization__is_active=True,
        ).select_related("user").order_by("created_at", "id")
        return Response(OrganizationMemberSerializer(members, many=True).data)


class OrganizationMemberDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def _get_actor_membership(self, request, organization_id):
        return get_active_membership_or_404(
            user=request.user,
            organization_id=organization_id,
            roles=[Membership.Role.OWNER, Membership.Role.ADMIN],
        )

    def _lock_active_organization(self, organization_id):
        # Serialize owner-role changes per organization before locking memberships.
        return get_object_or_404(
            Organization.objects.select_for_update(),
            id=organization_id,
            is_active=True,
        )

    def _get_target(self, organization_id, membership_id, *, lock=False):
        queryset = Membership.objects.filter(
            organization_id=organization_id,
            organization__is_active=True,
            is_active=True,
        )
        if lock:
            queryset = queryset.select_for_update()
        return get_object_or_404(queryset, id=membership_id)

    @transaction.atomic
    def patch(self, request, organization_id, membership_id):
        self._lock_active_organization(organization_id)
        actor = self._get_actor_membership(request, organization_id)
        target = self._get_target(organization_id, membership_id, lock=True)

        if target.user_id == request.user.id:
            raise PermissionDenied("You cannot change your own membership role.")

        serializer = MembershipRoleUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_role = serializer.validated_data["role"]

        if actor.role == Membership.Role.ADMIN and (
            target.role in {Membership.Role.OWNER, Membership.Role.ADMIN}
            or new_role in {Membership.Role.OWNER, Membership.Role.ADMIN}
        ):
            raise PermissionDenied("Admins may manage editor and viewer memberships only.")

        if target.role == Membership.Role.OWNER and new_role != Membership.Role.OWNER:
            owner_count = Membership.objects.filter(
                organization_id=organization_id,
                role=Membership.Role.OWNER,
                is_active=True,
            ).count()
            if owner_count <= 1:
                raise PermissionDenied("An organization must retain at least one active owner.")

        old_role = target.role
        target.role = new_role
        target.save(update_fields=["role"])
        record_audit(actor=request.user, organization=target.organization, action="membership.role_changed",
                     target_type="membership", target_id=target.id,
                     metadata={"from_role": old_role, "to_role": new_role})
        return Response(OrganizationMemberSerializer(target).data)

    @transaction.atomic
    def delete(self, request, organization_id, membership_id):
        self._lock_active_organization(organization_id)
        actor = self._get_actor_membership(request, organization_id)
        target = self._get_target(organization_id, membership_id, lock=True)

        if target.user_id == request.user.id:
            raise PermissionDenied("You cannot remove your own membership.")

        if actor.role == Membership.Role.ADMIN and target.role in {
            Membership.Role.OWNER,
            Membership.Role.ADMIN,
        }:
            raise PermissionDenied("Admins may remove editor and viewer memberships only.")

        if target.role == Membership.Role.OWNER:
            owner_count = Membership.objects.select_for_update().filter(
                organization_id=organization_id,
                role=Membership.Role.OWNER,
                is_active=True,
            ).count()
            if owner_count <= 1:
                raise PermissionDenied("An organization must retain at least one active owner.")

        target.is_active = False
        target.save(update_fields=["is_active"])
        record_audit(actor=request.user, organization=target.organization, action="membership.disabled",
                     target_type="membership", target_id=target.id, metadata={"role": target.role})
        return Response(status=204)



User = get_user_model()


class OrganizationInvitationListCreateView(APIView):
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = "invitation"
    permission_classes = [permissions.IsAuthenticated]

    def _actor(self, request, organization_id):
        return get_active_membership_or_404(
            user=request.user, organization_id=organization_id,
            roles=[Membership.Role.OWNER, Membership.Role.ADMIN],
        )

    def get(self, request, organization_id):
        self._actor(request, organization_id)
        invitations = MembershipInvitation.objects.filter(
            organization_id=organization_id,
            accepted_at__isnull=True, revoked_at__isnull=True,
            expires_at__gt=timezone.now(),
        ).order_by("-created_at")[:100]
        return Response([{
            "id": str(item.id), "email": item.email, "role": item.role,
            "expires_at": item.expires_at, "created_at": item.created_at,
        } for item in invitations])

    @transaction.atomic
    def post(self, request, organization_id):
        actor = self._actor(request, organization_id)
        serializer = MembershipInvitationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].strip().lower()
        role = serializer.validated_data["role"]
        if actor.role == Membership.Role.ADMIN and role == Membership.Role.ADMIN:
            raise PermissionDenied("Only an owner can invite another administrator.")
        if Membership.objects.filter(
            organization_id=organization_id, user__email__iexact=email, is_active=True
        ).exists():
            return Response({"detail": "This email already has an active membership."}, status=400)

        now = timezone.now()
        MembershipInvitation.objects.filter(
            organization_id=organization_id, email__iexact=email,
            accepted_at__isnull=True, revoked_at__isnull=True, expires_at__lte=now,
        ).update(revoked_at=now)
        if MembershipInvitation.objects.filter(
            organization_id=organization_id, email__iexact=email,
            accepted_at__isnull=True, revoked_at__isnull=True, expires_at__gt=now,
        ).exists():
            return Response({"detail": "A pending invitation already exists for this email."}, status=409)

        raw_token = secrets.token_urlsafe(32)
        invitation = MembershipInvitation.objects.create(
            organization=actor.organization, email=email, role=role,
            token_hash=hashlib.sha256(raw_token.encode("utf-8")).hexdigest(),
            invited_by=request.user, expires_at=now + timedelta(days=7),
        )
        accept_url = settings.AUTH_FRONTEND_URL.rstrip("/") + "/dashboard/?" + urlencode({
            "flow": "accept-invitation", "token": raw_token,
        })
        try:
            send_mail(
                subject=f"Invitation to join {actor.organization.name}",
                message=(
                    f"You have been invited to join {actor.organization.name} as {role}.\n\n"
                    f"Sign in with {email} and accept within 7 days:\n{accept_url}\n"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL, recipient_list=[email], fail_silently=False,
            )
        except Exception:
            invitation.delete()
            return Response({"detail": "Invitation email could not be sent. Please try again later."}, status=503)

        record_audit(
            actor=request.user, organization=actor.organization,
            action="membership.invitation_created", target_type="invitation",
            target_id=invitation.id, metadata={"role": role},
        )
        return Response({
            "id": str(invitation.id), "email": invitation.email,
            "role": invitation.role, "expires_at": invitation.expires_at,
        }, status=201)


class OrganizationInvitationDetailView(APIView):
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = "invitation"
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def delete(self, request, organization_id, invitation_id):
        actor = get_active_membership_or_404(
            user=request.user, organization_id=organization_id,
            roles=[Membership.Role.OWNER, Membership.Role.ADMIN],
        )
        invitation = get_object_or_404(
            MembershipInvitation.objects.select_for_update().filter(
                organization_id=organization_id,
                accepted_at__isnull=True, revoked_at__isnull=True,
            ), id=invitation_id,
        )
        if actor.role == Membership.Role.ADMIN and invitation.role == Membership.Role.ADMIN:
            raise PermissionDenied("Only an owner can revoke an administrator invitation.")
        invitation.revoked_at = timezone.now()
        invitation.save(update_fields=["revoked_at"])
        record_audit(
            actor=request.user, organization=actor.organization,
            action="membership.invitation_revoked", target_type="invitation",
            target_id=invitation.id, metadata={"role": invitation.role},
        )
        return Response(status=204)


class AcceptOrganizationInvitationView(APIView):
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = "invitation"
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        if request.user.email_verified_at is None:
            return Response({"detail": "Verify your email before accepting an invitation."}, status=403)
        raw_token = request.data.get("token", "")
        if not isinstance(raw_token, str) or len(raw_token) < 20 or len(raw_token) > 256:
            return Response({"detail": "Invalid or expired invitation."}, status=400)
        token_hash = hashlib.sha256(raw_token.encode("utf-8")).hexdigest()
        invitation = MembershipInvitation.objects.select_for_update().filter(
            token_hash=token_hash, accepted_at__isnull=True, revoked_at__isnull=True,
            expires_at__gt=timezone.now(), organization__is_active=True,
        ).select_related("organization").first()
        if invitation is None:
            return Response({"detail": "Invalid or expired invitation."}, status=400)
        if invitation.email.casefold() != request.user.email.casefold():
            return Response({"detail": "Sign in using the email address that received the invitation."}, status=403)

        membership = Membership.objects.select_for_update().filter(
            organization=invitation.organization, user=request.user,
        ).first()
        if membership and membership.is_active:
            return Response({"detail": "You already belong to this organization."}, status=400)
        if membership:
            membership.role = invitation.role
            membership.is_active = True
            membership.save(update_fields=["role", "is_active"])
        else:
            membership = Membership.objects.create(
                organization=invitation.organization, user=request.user,
                role=invitation.role, is_active=True,
            )
        invitation.accepted_at = timezone.now()
        invitation.save(update_fields=["accepted_at"])
        record_audit(
            actor=request.user, organization=invitation.organization,
            action="membership.invitation_accepted", target_type="membership",
            target_id=membership.id, metadata={"role": membership.role},
        )
        return Response({
            "organization_id": str(invitation.organization_id),
            "organization": invitation.organization.name,
            "role": membership.role,
        })
