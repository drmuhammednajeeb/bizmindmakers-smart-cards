from django.urls import path
from .views import platform_dashboard_page

urlpatterns = [path("", platform_dashboard_page, name="platform-dashboard")]
