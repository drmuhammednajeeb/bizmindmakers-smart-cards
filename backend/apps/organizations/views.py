from django.db import transaction
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .access import get_accessible_organizations, get_active_membership_or_404
from .models import Membership, Organization
from .serializers import OrganizationCreateSerializer, OrganizationSerializer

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
