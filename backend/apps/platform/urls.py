from django.urls import path
from .views import (
    PlatformCardListView, PlatformCardStatusView,
    PlatformOrganizationListView, PlatformOrganizationStatusView,
    PlatformOverviewView, PlatformUserListView, PlatformUserStatusView, PlatformAuditLogView,
)

urlpatterns = [
    path("overview/", PlatformOverviewView.as_view()),
    path("audit/", PlatformAuditLogView.as_view()),
    path("organizations/", PlatformOrganizationListView.as_view()),
    path("organizations/<uuid:organization_id>/status/", PlatformOrganizationStatusView.as_view()),
    path("users/", PlatformUserListView.as_view()),
    path("users/<int:user_id>/status/", PlatformUserStatusView.as_view()),
    path("cards/", PlatformCardListView.as_view()),
    path("cards/<uuid:card_id>/status/", PlatformCardStatusView.as_view()),
]
