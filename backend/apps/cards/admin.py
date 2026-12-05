from django.contrib import admin

from .models import Card, CardLink, CardTheme


class CardLinkInline(admin.TabularInline):
    model = CardLink
    extra = 0


class CardThemeInline(admin.StackedInline):
    model = CardTheme
    extra = 0
    max_num = 1


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ("display_name", "title", "slug", "organization", "status", "is_archived")
    list_filter = ("status", "is_archived", "organization")
    search_fields = ("display_name", "title", "slug", "email")
    readonly_fields = ("id", "created_at", "updated_at")
    inlines = (CardLinkInline, CardThemeInline)


@admin.register(CardLink)
class CardLinkAdmin(admin.ModelAdmin):
    list_display = ("label", "kind", "card", "is_active", "sort_order")
    list_filter = ("kind", "is_active")
    search_fields = ("label", "url", "card__slug")


@admin.register(CardTheme)
class CardThemeAdmin(admin.ModelAdmin):
    list_display = ("card", "preset", "primary_color", "accent_color")

from .models import CardDailyMetric
admin.site.register(CardDailyMetric)
