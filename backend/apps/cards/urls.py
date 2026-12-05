from django.urls import path

from .views import (
    CardLinkDetailView,
    CardLinkListCreateView,
    CardThemeView,
    OrganizationCardDetailView,
    OrganizationCardListCreateView,
    OrganizationAnalyticsView,
    OrganizationAuditLogView,
    PublicCardQrView,
    PublicCardVCardView,
    PublicCardView,
)

urlpatterns = [
    path("organizations/<uuid:organization_id>/analytics/", OrganizationAnalyticsView.as_view(), name="organization-analytics"),
    path("organizations/<uuid:organization_id>/audit/", OrganizationAuditLogView.as_view(), name="organization-audit-log"),
    path(
        "organizations/<uuid:organization_id>/cards/",
        OrganizationCardListCreateView.as_view(),
        name="organization-card-list-create",
    ),
    path(
        "organizations/<uuid:organization_id>/cards/<uuid:card_id>/",
        OrganizationCardDetailView.as_view(),
        name="organization-card-detail",
    ),
    path(
        "organizations/<uuid:organization_id>/cards/<uuid:card_id>/links/",
        CardLinkListCreateView.as_view(),
        name="organization-card-links",
    ),
    path(
        "organizations/<uuid:organization_id>/cards/<uuid:card_id>/links/<uuid:link_id>/",
        CardLinkDetailView.as_view(),
        name="organization-card-link-detail",
    ),
    path(
        "organizations/<uuid:organization_id>/cards/<uuid:card_id>/theme/",
        CardThemeView.as_view(),
        name="organization-card-theme",
    ),
    path("public/cards/<slug:slug>/", PublicCardView.as_view(), name="public-card-detail"),
    path("public/cards/<slug:slug>/qr.svg", PublicCardQrView.as_view(), name="public-card-qr"),
    path("public/cards/<slug:slug>/vcard/", PublicCardVCardView.as_view(), name="public-card-vcard"),
]
