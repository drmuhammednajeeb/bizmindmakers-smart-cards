from rest_framework import serializers

from .models import Invitation, Membership, Tenant


class MembershipSummarySerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Membership
        fields = ("id", "email", "full_name", "role", "is_active", "created_at")
        read_only_fields = fields

    def get_full_name(self, obj):
        return obj.user.get_full_name().strip()


class InvitationSummarySerializer(serializers.ModelSerializer):
    invited_by_email = serializers.EmailField(source="invited_by.email", read_only=True, allow_null=True)

    class Meta:
        model = Invitation
        fields = ("id", "email", "role", "invited_by_email", "expires_at", "accepted_at", "revoked_at", "created_at")
        read_only_fields = fields


class CreateInvitationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    role = serializers.ChoiceField(choices=(Membership.Role.ADMIN, Membership.Role.EDITOR, Membership.Role.VIEWER))

    def validate_email(self, value):
        return value.strip().lower()


class ChangeMembershipRoleSerializer(serializers.Serializer):
    role = serializers.ChoiceField(choices=(Membership.Role.ADMIN, Membership.Role.EDITOR, Membership.Role.VIEWER))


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
        return {"role": membership.role, "is_active": membership.is_active}
