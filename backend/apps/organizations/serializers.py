from rest_framework import serializers

from .models import Membership, Tenant


class MembershipSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Membership
        fields = ("role", "is_active")
        read_only_fields = fields


class TenantSummarySerializer(serializers.ModelSerializer):
    membership = serializers.SerializerMethodField()

    class Meta:
        model = Tenant
        fields = ("id", "name", "slug", "created_at", "membership")
        read_only_fields = fields

    def get_membership(self, obj):
        membership = self.context.get("membership")
        if membership is None or membership.tenant_id != obj.id:
            return None
        return MembershipSummarySerializer(membership).data
