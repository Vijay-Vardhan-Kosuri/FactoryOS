import threading

_audit_context = threading.local()


def get_audit_context() -> dict:
    return getattr(_audit_context, "data", {})


def clear_audit_context():
    if hasattr(_audit_context, "data"):
        del _audit_context.data


class AuditContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        xff = request.META.get("HTTP_X_FORWARDED_FOR")
        ip = xff.split(",")[0].strip() if xff else request.META.get("REMOTE_ADDR")
        _audit_context.data = {
            "ip_address": ip,
            "user_agent": request.META.get("HTTP_USER_AGENT", "")[:512],
            "request_path": request.path[:255],
            "user": getattr(request, "user", None),
        }
        try:
            return self.get_response(request)
        finally:
            clear_audit_context()
