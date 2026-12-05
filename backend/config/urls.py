from django.contrib import admin
from django.urls import path

from apps.accounts.views import (
    CurrentUserView,
    LoginView,
    LogoutView,
    RegisterView,
    csrf_cookie,
)
from apps.cards.views import TenantCardDetailView, TenantCardListCreateView
from apps.organizations.views import TenantDetailView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/csrf/", csrf_cookie, name="auth-csrf"),
    path("api/auth/register/", RegisterView.as_view(), name="auth-register"),
    path("api/auth/login/", LoginView.as_view(), name="auth-login"),
    path("api/auth/logout/", LogoutView.as_view(), name="auth-logout"),
    path("api/auth/me/", CurrentUserView.as_view(), name="auth-me"),
    path("api/tenants/<slug:tenant_slug>/", TenantDetailView.as_view(), name="tenant-detail"),
    path("api/tenants/<slug:tenant_slug>/cards/", TenantCardListCreateView.as_view(), name="tenant-card-list"),
    path("api/tenants/<slug:tenant_slug>/cards/<int:card_id>/", TenantCardDetailView.as_view(), name="tenant-card-detail"),
]