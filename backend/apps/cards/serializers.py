from django.conf import settings
from django.core.validators import URLValidator
from rest_framework import serializers

from .models import Card, CardLink, CardTheme


class CardLinkSerializer(serializers.ModelSerializer):
    url = serializers.URLField(validators=[URLValidator(schemes=["http", "https"])])
    class Meta:
        model = CardLink
        fields = ("id", "kind", "label", "url", "sort_order", "is_active", "created_at")
        read_only_fields = ("id", "created_at")


class CardThemeSerializer(serializers.ModelSerializer):
    class Meta:
        model = CardTheme
        fields = ("preset", "primary_color", "accent_color", "updated_at")
        read_only_fields = ("updated_at",)


class CardSerializer(serializers.ModelSerializer):
    public_url = serializers.SerializerMethodField()
    website = serializers.URLField(required=False, allow_blank=True, validators=[URLValidator(schemes=["http", "https"])])
    avatar_url = serializers.URLField(required=False, allow_blank=True, validators=[URLValidator(schemes=["http", "https"])])
    links = CardLinkSerializer(many=True, read_only=True)
    theme = CardThemeSerializer(read_only=True)

    class Meta:
        model = Card
        fields = (
            "id",
            "public_url",
            "title",
            "slug",
            "status",
            "display_name",
            "job_title",
            "company",
            "bio",
            "email",
            "phone",
            "whatsapp",
            "website",
            "address",
            "city",
            "country",
            "avatar_url",
            "show_email",
            "show_phone",
            "show_address",
            "links",
            "theme",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "public_url", "links", "theme", "created_at", "updated_at")

    def get_public_url(self, obj):
        return f"{settings.CARD_PUBLIC_BASE_URL.rstrip('/')}/{obj.slug}/"


class PublicCardLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = CardLink
        fields = ("kind", "label", "url", "sort_order")


class PublicCardSerializer(serializers.ModelSerializer):
    links = serializers.SerializerMethodField()
    theme = serializers.SerializerMethodField()
    public_url = serializers.SerializerMethodField()
    nfc_url = serializers.SerializerMethodField()
    qr_url = serializers.SerializerMethodField()
    vcard_url = serializers.SerializerMethodField()

    class Meta:
        model = Card
        fields = (
            "title",
            "slug",
            "display_name",
            "job_title",
            "company",
            "bio",
            "email",
            "phone",
            "whatsapp",
            "website",
            "address",
            "city",
            "country",
            "avatar_url",
            "links",
            "theme",
            "public_url",
            "nfc_url",
            "qr_url",
            "vcard_url",
        )

    def get_public_url(self, obj):
        return f"{settings.CARD_PUBLIC_BASE_URL.rstrip('/')}/{obj.slug}/"

    def get_nfc_url(self, obj):
        return self.get_public_url(obj)

    def get_qr_url(self, obj):
        return f"/api/v1/cards/public/cards/{obj.slug}/qr.svg"

    def get_vcard_url(self, obj):
        return f"/api/v1/cards/public/cards/{obj.slug}/vcard/"

    def get_links(self, obj):
        links = obj.links.filter(is_active=True)
        return PublicCardLinkSerializer(links, many=True).data

    def get_theme(self, obj):
        try:
            theme = obj.theme
        except CardTheme.DoesNotExist:
            return None
        return CardThemeSerializer(theme).data

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if not instance.show_email:
            data.pop("email", None)
        if not instance.show_phone:
            data.pop("phone", None)
            data.pop("whatsapp", None)
        if not instance.show_address:
            data.pop("address", None)
            data.pop("city", None)
            data.pop("country", None)
        return data
