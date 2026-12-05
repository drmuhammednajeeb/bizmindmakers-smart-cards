from django.contrib import admin

from .models import Card, CardDailyMetric, CardLink, CardTheme


class ReadOnlyInlineMixin:
    extra = 0
    can_delete = False

    def has_add_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class CardLinkInline(ReadOnlyInlineMixin, admin.TabularInline):
    model = CardLink
    readonly_fields = ("id", "kind", "label", "url", "sort_order", "is_active", "created_at")


class CardThemeInline(ReadOnlyInlineMixin, admin.StackedInline):
    model = CardTheme
    max_num = 1
    readonly_fields = ("card", "preset", "primary_color", "accent_color", "updated_at")


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ("display_name", "title", "slug", "organization", "status", "is_archived")
    list_filter = ("status", "is_archived", "organization")
    search_fields = ("display_name", "title", "slug", "email")
    readonly_fields = (
        "id", "organization", "title", "slug", "status", "display_name", "job_title",
        "company", "bio", "email", "phone", "whatsapp", "website", "address", "city",
        "country", "avatar_url", "show_email", "show_phone", "show_address",
        "is_archived", "created_at", "updated_at",
    )
    inlines = (CardLinkInline, CardThemeInline)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(CardLink)
class CardLinkAdmin(admin.ModelAdmin):
    list_display = ("label", "kind", "card", "is_active", "sort_order")
    list_filter = ("kind", "is_active")
    search_fields = ("label", "url", "card__slug")
    readonly_fields = ("id", "card", "kind", "label", "url", "sort_order", "is_active", "created_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(CardTheme)
class CardThemeAdmin(admin.ModelAdmin):
    list_display = ("card", "preset", "primary_color", "accent_color")
    readonly_fields = ("card", "preset", "primary_color", "accent_color", "updated_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(CardDailyMetric)
class CardDailyMetricAdmin(admin.ModelAdmin):
    list_display = ("card", "metric_date", "page_views", "qr_requests", "vcard_downloads")
    list_filter = ("metric_date",)
    readonly_fields = ("card", "metric_date", "page_views", "qr_requests", "vcard_downloads", "created_at", "updated_at")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
