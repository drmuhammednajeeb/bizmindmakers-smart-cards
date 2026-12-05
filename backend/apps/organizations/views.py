from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import permissions
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.platform.audit import record_audit

from .access import get_accessible_organizations, get_active_membership_or_404
from .models import Membership, Organization
from .serializers import (
    MembershipRoleUpdateSerializer,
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
            owner_count = Membership.objects.select_for_update().filter(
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
