"""Core model bases: UUID pks, timestamps, tenant scoping (FROZEN)."""
from uuid import uuid4

from django.db import models

from apps.core.context import get_current_tenant


class TimeStampedModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class TenantManager(models.Manager):
    """Default manager that auto-scopes queries to the current tenant (contextvar)."""

    def get_queryset(self):
        qs = super().get_queryset()
        tenant = get_current_tenant()
        if tenant is not None:
            qs = qs.filter(tenant=tenant)
        return qs


class TenantScopedModel(TimeStampedModel):
    """Base for all business data: every row belongs to exactly one tenant."""

    tenant = models.ForeignKey(
        "tenancy.Tenant", on_delete=models.PROTECT, related_name="%(class)ss"
    )

    objects = TenantManager()
    all_objects = models.Manager()  # bypasses the tenant filter (internal/admin use)

    class Meta:
        abstract = True
