from django.contrib import admin
from django.urls import include, path

from apps.cards.views import PublicCardPageView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("c/<slug:slug>/", PublicCardPageView.as_view(), name="public-card-page"),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/cards/", include("apps.cards.urls")),
    path("api/v1/organizations/", include("apps.organizations.urls")),
]
