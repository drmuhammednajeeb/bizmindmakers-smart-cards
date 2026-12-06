import ipaddress
import re
from urllib.parse import urlencode, urlsplit

from django.core.validators import validate_email
from django.urls import reverse
from rest_framework import serializers

from .models import Card, CardLink


def validate_card_link_target(kind, value):
    """Allow only kind-appropriate destinations; reject executable and local URLs."""
    value = value.strip()
    if not value or any(ord(char) < 32 for char in value):
        raise serializers.ValidationError("رابط الوجهة غير صالح.")

    try:
        parsed = urlsplit(value)
    except ValueError as exc:
        raise serializers.ValidationError("رابط الوجهة غير صالح.") from exc

    if kind == CardLink.Kind.PHONE:
        digits = re.sub(r"\\D", "", parsed.path)
        if (
            parsed.scheme != "tel"
            or not re.fullmatch(r"\\+?[0-9(). -]{5,24}", parsed.path)
            or not 5 <= len(digits) <= 15
        ):
            raise serializers.ValidationError("رابط الهاتف يجب أن يكون بصيغة tel: ورقم هاتف صالح.")
        return value

    if kind == CardLink.Kind.EMAIL:
        if parsed.scheme != "mailto" or parsed.query or parsed.fragment:
            raise serializers.ValidationError("رابط البريد يجب أن يكون بصيغة mailto:.")
        try:
            validate_email(parsed.path)
        except Exception as exc:
            raise serializers.ValidationError("عنوان البريد داخل الرابط غير صالح.") from exc
        return value

    if "\\\\" in value or any(char.isspace() for char in value):
        raise serializers.ValidationError("لا يُسمح بالمسافات أو الشرطة العكسية في روابط الويب.")
    try:
        parsed.port
    except ValueError as exc:
        raise serializers.ValidationError("منفذ الرابط غير صالح.") from exc

    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise serializers.ValidationError("يجب استخدام رابط HTTPS آمن.")

    hostname = parsed.hostname.rstrip(".").lower()
    if kind == CardLink.Kind.WHATSAPP and hostname not in {
        "wa.me", "api.whatsapp.com", "whatsapp.com",
    }:
        raise serializers.ValidationError("استخدم رابط WhatsApp الرسمي مثل wa.me.")
    if kind == CardLink.Kind.WHATSAPP and hostname == "wa.me":
        if not re.fullmatch(r"/[0-9]{7,15}/?", parsed.path):
            raise serializers.ValidationError("رقم WhatsApp في الرابط غير صالح.")

    try:
        address = ipaddress.ip_address(hostname)
    except ValueError:
        address = None
    if address and not address.is_global:
        raise serializers.ValidationError("لا يُسمح بعناوين IP غير العامة.")

    if hostname in {"localhost", "localhost.localdomain"} or hostname.endswith(
        (".localhost", ".local", ".internal", ".lan")
    ):
        raise serializers.ValidationError("لا يُسمح بأسماء مضيفي الشبكات الداخلية.")

    return value


class CardLinkSerializer(serializers.ModelSerializer):
    url = serializers.CharField(max_length=1000)

    class Meta:
        model = CardLink
        fields = ("id", "kind", "label", "url", "sort_order", "is_visible")
        read_only_fields = ("id",)

    def validate_url(self, value):
        kind = self.initial_data.get("kind", getattr(self.instance, "kind", CardLink.Kind.OTHER))
        return validate_card_link_target(kind, value)

    def validate_label(self, value):
        value = value.strip()
        if not value:
            raise serializers.ValidationError("اسم الرابط مطلوب.")
        return value

    def validate(self, attrs):
        kind = attrs.get("kind", getattr(self.instance, "kind", CardLink.Kind.OTHER))
        url = attrs.get("url", getattr(self.instance, "url", ""))
        if url:
            attrs["url"] = validate_card_link_target(kind, url)
        return attrs


class CardSerializer(serializers.ModelSerializer):
    links = CardLinkSerializer(many=True, read_only=True)

    class Meta:
        model = Card
        fields = (
            "id", "slug", "display_name", "job_title", "company", "bio",
            "phone", "email", "website", "location", "status", "links",
            "created_at", "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

    def validate_status(self, value):
        request = self.context.get("request")
        if value == Card.Status.PUBLISHED and request and not request.user.is_authenticated:
            raise serializers.ValidationError("Authentication required.")
        return value


class PublicCardLinkSerializer(serializers.ModelSerializer):
    click_url = serializers.SerializerMethodField()

    class Meta:
        model = CardLink
        fields = ("id", "kind", "label", "sort_order", "click_url")

    def get_click_url(self, obj):
        request = self.context.get("request")
        source = request.query_params.get("src", "direct") if request else "direct"
        allowed = {"qr", "nfc", "direct", "share", "unknown"}
        if source not in allowed:
            source = "unknown"
        path = reverse(
            "public-card-link-click",
            kwargs={"slug": obj.card.slug, "link_id": obj.id},
        )
        return f"{path}?{urlencode({'src': source})}"


class PublicCardSerializer(serializers.ModelSerializer):
    links = PublicCardLinkSerializer(many=True, read_only=True)

    class Meta:
        model = Card
        fields = (
            "slug", "display_name", "job_title", "company", "bio",
            "phone", "email", "website", "location", "links",
        )
