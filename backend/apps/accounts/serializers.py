from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.text import slugify
from rest_framework import serializers

from apps.organizations.models import Membership, Tenant

User = get_user_model()


class RegistrationSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False, min_length=12)
    full_name = serializers.CharField(max_length=150)
    workspace_name = serializers.CharField(max_length=160)

    def validate_email(self, value):
        value = User.objects.normalize_email(value).strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("تعذر إنشاء الحساب بهذه البيانات.")
        return value

    def validate_password(self, value):
        try:
            password_validation.validate_password(value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError(list(exc.messages)) from exc
        return value

    def create(self, validated_data):
        from django.db import transaction
        from uuid import uuid4

        full_name = validated_data.pop("full_name").strip()
        workspace_name = validated_data.pop("workspace_name").strip()
        base = slugify(workspace_name)[:55] or "workspace"
        slug = f"{base}-{uuid4().hex[:8]}"
        first_name, _, last_name = full_name.partition(" ")
        with transaction.atomic():
            user = User.objects.create_user(
                email=validated_data["email"],
                password=validated_data["password"],
                first_name=first_name,
                last_name=last_name,
            )
            tenant = Tenant.objects.create(name=workspace_name, slug=slug)
            Membership.objects.create(tenant=tenant, user=user, role=Membership.Role.OWNER)
        return user


class UserSerializer(serializers.ModelSerializer):
    workspaces = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "date_joined", "workspaces")
        read_only_fields = fields

    def get_workspaces(self, obj):
        memberships = (
            Membership.objects.select_related("tenant")
            .filter(user=obj, is_active=True, tenant__is_active=True)
            .order_by("tenant__name")
        )
        return [
            {
                "id": item.tenant_id,
                "name": item.tenant.name,
                "slug": item.tenant.slug,
                "role": item.role,
            }
            for item in memberships
        ]
