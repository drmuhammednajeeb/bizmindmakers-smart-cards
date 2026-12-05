from django.urls import path
from .views import (
    OrganizationDetailView,
    OrganizationListCreateView,
    OrganizationMemberDetailView,
    OrganizationMembersView,
    OrganizationInvitationListCreateView,
    OrganizationInvitationDetailView,
    AcceptOrganizationInvitationView,
)

urlpatterns = [
    path("invitations/accept/", AcceptOrganizationInvitationView.as_view(), name="organization-invitation-accept"),
    path("<uuid:organization_id>/invitations/", OrganizationInvitationListCreateView.as_view(), name="organization-invitation-list-create"),
    path("<uuid:organization_id>/invitations/<uuid:invitation_id>/", OrganizationInvitationDetailView.as_view(), name="organization-invitation-detail"),
    path("", OrganizationListCreateView.as_view(), name="organization-list-create"),
    path("<uuid:organization_id>/", OrganizationDetailView.as_view(), name="organization-detail"),
    path("<uuid:organization_id>/members/", OrganizationMembersView.as_view(), name="organization-members"),
    path(
        "<uuid:organization_id>/members/<uuid:membership_id>/",
        OrganizationMemberDetailView.as_view(),
        name="organization-member-detail",
    ),
]
