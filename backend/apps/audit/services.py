from typing import Any

from .middleware import get_audit_context
from .models import AuditLog


def log_audit_event(
    *,
    action: str,
    module: str,
    actor: Any = None,
    actor_email: str = "",
    entity_type: str = "",
    entity_id: Any = "",
    entity_repr: str = "",
    changes: dict | None = None,
    severity: str = "INFO",
    ip_address: str | None = None,
) -> AuditLog:
    ctx = get_audit_context()
    resolved_actor = actor
    if resolved_actor is None:
        ctx_user = ctx.get("user")
        if ctx_user is not None and getattr(ctx_user, "is_authenticated", False):
            resolved_actor = ctx_user

    resolved_email = actor_email
    if not resolved_email and resolved_actor is not None:
        resolved_email = getattr(resolved_actor, "email", "")

    return AuditLog.objects.create(
        actor=resolved_actor,
        actor_email=resolved_email,
        action=action,
        module=module,
        entity_type=entity_type,
        entity_id=str(entity_id) if entity_id is not None else "",
        entity_repr=str(entity_repr)[:255],
        changes=changes or {},
        ip_address=ip_address or ctx.get("ip_address"),
        user_agent=ctx.get("user_agent", ""),
        request_path=ctx.get("request_path", ""),
        severity=severity,
    )
