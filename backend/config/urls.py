from django.contrib import admin
from django.urls import include, path

from apps.cards.views import PublicCardPageView, customer_dashboard_page

urlpatterns = [
    path("admin/", admin.site.urls),
    path("c/<slug:slug>/", PublicCardPageView.as_view(), name="public-card-page"),
    path("dashboard/", customer_dashboard_page, name="customer-dashboard"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/cards/", include("apps.cards.urls")),
    path("api/v1/organizations/", include("apps.organizations.urls")),
    path("api/v1/platform/", include("apps.platform.urls")),
    path("platform/", include("apps.platform.page_urls")),
]
