from rest_framework import serializers

from .models import Card, CardLink


class CardLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = CardLink
        fields = ("id", "kind", "label", "url", "sort_order", "is_visible")
        read_only_fields = ("id",)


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
