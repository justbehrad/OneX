# OneX — Canonical Data Model (FROZEN at Wave 0)

## Conventions
- Every business model inherits `core.TenantScopedModel` (UUID pk, tenant FK, created_at/updated_at).
- Cross-module references use loose pairs: `object_type` slug + `object_id` UUID — no cross-module hard FKs.
- OBJECT_TYPE slugs: `contacts.account`, `contacts.contact`, `crm.lead`, `crm.opportunity`, `projects.project`, `projects.task`, `contracts.proposal`, `contracts.contract`, `documents.document`.
- Extensions are additive (new models, new nullable/defaulted fields). Renaming/removing frozen fields requires a contract change request.

## FROZEN seed models (implemented in the Wave 0 scaffold — workers build around them)

```python
# apps/tenancy/models.py
class Tenant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    plan = models.CharField(max_length=32, default="free")
    is_active = models.BooleanField(default=True)
    created_at / updated_at

# apps/identity/models.py   (AUTH_USER_MODEL = "identity.User")
class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey("tenancy.Tenant", on_delete=models.PROTECT, related_name="users")
    email = models.EmailField(unique=True)          # USERNAME_FIELD = "email"
    full_name = models.CharField(max_length=200, blank=True)
    locale = models.CharField(max_length=8, default="en")
    timezone = models.CharField(max_length=64, default="UTC")
    is_active, is_staff, date_joined

# apps/rbac/models.py
class Role(models.Model):
    tenant = models.ForeignKey("tenancy.Tenant", null=True, blank=True, on_delete=models.CASCADE)
    codename = models.SlugField(max_length=64)      # owner|admin|manager|member|custom
    name = models.CharField(max_length=100)
    permissions = models.JSONField(default=list, blank=True)   # ["crm.lead.view", "crm.*"]
    is_system = models.BooleanField(default=False)
    unique_together: (tenant, codename)
class UserRole(models.Model):
    user = models.ForeignKey(AUTH_USER_MODEL, related_name="role_assignments")
    role = models.ForeignKey(Role, related_name="assignments")
    unique_together: (user, role)

# apps/contacts/models.py
class Account(TenantScopedModel):
    name Char(200); owner FK(user, null); industry Char(100, blank); website URLField(blank)
    status Char(32, default "active"); tags JSONField(default=list)
class Contact(TenantScopedModel):
    account FK(contacts.Account, null); first_name/last_name Char(100, blank)
    email EmailField(blank); phone Char(40, blank); title Char(120, blank)
    owner FK(user, null); tags JSONField(default=list)
    @property full_name

# apps/events/models.py
class EventOutbox(models.Model):
    id UUID pk; name Char(100, indexed); tenant_id UUID(null, indexed); actor_id UUID(null)
    correlation_id UUID(null); payload JSONField(default=dict)
    status pending|sent|failed; attempts PositiveInt(default 0); created_at; processed_at(null)

# apps/core/models.py
class TimeStampedModel: id UUID pk; created_at; updated_at
class TenantScopedModel(TimeStampedModel):
    tenant = FK("tenancy.Tenant", PROTECT, related_name="%(class)ss")
    objects = TenantManager()      # auto-filters by contextvar tenant
    all_objects = models.Manager() # bypasses tenant filter (internal/admin only)
```

## Frozen signatures owned by Wave 1 workers (implement EXACTLY these, may extend additively)

```python
# apps/notifications/models.py  (W1/A7)
class Notification(TenantScopedModel):
    recipient FK(user, related_name="notifications"); kind Char(50); title Char(200)
    body Text(blank); data JSONField(default=dict); read_at DateTime(null)
class TaskItem(TenantScopedModel):
    assignee FK(user, null); title Char(200); description Text(blank)
    due_at DateTime(null); status open|done|cancelled
    object_type Char(64, blank); object_id UUID(null)

# apps/documents/models.py  (W1/A9)
class Document(TenantScopedModel):
    title Char(200); file FileField(upload_to="docs/%Y/%m/"); mime Char(100, blank)
    size PositiveInt(default 0); sha256 Char(64, blank); uploaded_by FK(user, null)
    object_type Char(64, blank); object_id UUID(null)

# apps/audit/models.py  (W1/A9)
class AuditEvent(TenantScopedModel):
    actor FK(user, null); action Char(100); object_type Char(64, blank); object_id UUID(null)
    before JSONField(null); after JSONField(null); ip Char(64, blank)
# apps/audit/services.py: record(actor, action, object_type="", object_id=None, before=None, after=None, ip="")

# apps/ai/core/models.py  (seeded W0; C6 hardens)
class AICall(TenantScopedModel):
    user FK(user, null); capability Char(50); model_id Char(100); model_version Char(50)
    prompt_id Char(100, blank); input_ref JSONField(default=dict); output JSONField(default=dict)
    confidence Float(null); latency_ms PositiveInt(null); input_tokens Int(default 0)
    output_tokens Int(default 0); status Char(20, default "ok")
class AIProposal(TenantScopedModel):
    created_by FK(user, null); capability Char(50); object_type Char(64, blank)
    object_id UUID(null); payload JSONField(default=dict)
    status pending|approved|rejected|executed
    decided_by FK(user, null); decided_at DateTime(null); executed_at DateTime(null); result JSONField(null)
class PromptTemplate(models.Model):
    pid Char(100); version PositiveInt(default 1); template Text; schema JSONField(null)
    unique_together: (pid, version)
```

## Rules
- Tenant scoping is automatic via the default manager + tenancy middleware; never write `.objects.filter(tenant=...)` manually in views.
- Deleting a Tenant cascades nothing silently: business FKs use PROTECT on tenant.
- Every list endpoint must be tenant-scoped AND permission-guarded.
