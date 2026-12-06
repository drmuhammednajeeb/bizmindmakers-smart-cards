from django.contrib import admin
from django.urls import path

from apps.cards.pages import home_page, public_card_page, workspace_page

from apps.accounts.views import CurrentUserView, LoginView, LogoutView, RegisterView, csrf_cookie
from apps.cards.views import (
    PublicCardActionClickView, PublicCardAssetView, PublicCardDetailView, PublicCardLinkClickView, PublicCardPhotoView,
    TenantAnalyticsView, TenantCardDetailView, TenantCardPhotoView, TenantCardLinkDetailView,
    TenantCardLinkListCreateView, TenantCardListCreateView,
)
from apps.organizations.views import (
    AcceptInvitationView, TenantDetailView, TenantInvitationListCreateView,
    TenantInvitationRevokeView, TenantMemberListView, TenantMembershipDetailView,
)

urlpatterns = [
    path("", home_page, name="home"),
    path("workspace/<slug:tenant_slug>/", workspace_page, name="workspace-page"),
    path("c/<slug:slug>/", public_card_page, name="public-card-page"),
    path("admin/", admin.site.urls),
    path("api/auth/csrf/", csrf_cookie, name="auth-csrf"),
    path("api/auth/register/", RegisterView.as_view(), name="auth-register"),
    path("api/auth/login/", LoginView.as_view(), name="auth-login"),
    path("api/auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("api/auth/me/", CurrentUserView.as_view(), name="auth-me"),
    path("api/invitations/accept/", AcceptInvitationView.as_view(), name="invitation-accept"),
    path("api/public/cards/<slug:slug>/", PublicCardDetailView.as_view(), name="public-card-detail"),
    path("api/public/cards/<slug:slug>/photo/", PublicCardPhotoView.as_view(), name="public-card-photo"),
    path("api/public/cards/<slug:slug>/links/<int:link_id>/click/", PublicCardLinkClickView.as_view(), name="public-card-link-click"),
    path("api/public/cards/<slug:slug>/actions/<str:action>/click/", PublicCardActionClickView.as_view(), name="public-card-action-click"),
    path("api/public/cards/<slug:slug>/qr/", PublicCardAssetView.as_view(), {"asset": "qr"}, name="public-card-qr"),
    path("api/public/cards/<slug:slug>/vcard/", PublicCardAssetView.as_view(), {"asset": "vcard"}, name="public-card-vcard"),
    path("api/tenants/<slug:tenant_slug>/", TenantDetailView.as_view(), name="tenant-detail"),
    path("api/tenants/<slug:tenant_slug>/members/", TenantMemberListView.as_view(), name="tenant-members"),
    path("api/tenants/<slug:tenant_slug>/members/<int:membership_id>/", TenantMembershipDetailView.as_view(), name="tenant-membership-detail"),
    path("api/tenants/<slug:tenant_slug>/invitations/", TenantInvitationListCreateView.as_view(), name="tenant-invitations"),
    path("api/tenants/<slug:tenant_slug>/invitations/<int:invitation_id>/revoke/", TenantInvitationRevokeView.as_view(), name="tenant-invitation-revoke"),
    path("api/tenants/<slug:tenant_slug>/cards/", TenantCardListCreateView.as_view(), name="tenant-card-list"),
    path("api/tenants/<slug:tenant_slug>/cards/<int:card_id>/", TenantCardDetailView.as_view(), name="tenant-card-detail"),
    path("api/tenants/<slug:tenant_slug>/cards/<int:card_id>/photo/", TenantCardPhotoView.as_view(), name="tenant-card-photo"),
    path("api/tenants/<slug:tenant_slug>/cards/<int:card_id>/links/", TenantCardLinkListCreateView.as_view(), name="tenant-card-links"),
    path("api/tenants/<slug:tenant_slug>/cards/<int:card_id>/links/<int:link_id>/", TenantCardLinkDetailView.as_view(), name="tenant-card-link-detail"),
    path("api/tenants/<slug:tenant_slug>/analytics/", TenantAnalyticsView.as_view(), name="tenant-analytics"),
]
