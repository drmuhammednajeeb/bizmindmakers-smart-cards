import uuid
from django.conf import settings
from django.db import models
from django.db.models import Q

class Organization(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=80, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name


class Membership(models.Model):
    class Role(models.TextChoices):
        OWNER = "OWNER", "Owner"
        ADMIN = "ADMIN", "Admin"
        EDITOR = "EDITOR", "Editor"
        VIEWER = "VIEWER", "Viewer"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="organization_memberships")
    role = models.CharField(max_length=12, choices=Role.choices)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("organization", "user"), name="uniq_org_user_membership"),
            models.CheckConstraint(condition=Q(role__in=["OWNER", "ADMIN", "EDITOR", "VIEWER"]), name="membership_role_valid"),
        ]
        indexes = [
            models.Index(fields=("user", "is_active"), name="membership_user_active_idx"),
            models.Index(fields=("organization", "is_active"), name="membership_org_active_idx"),
        ]

    def __str__(self):
        return f"{self.user_id}:{self.organization_id}:{self.role}"
