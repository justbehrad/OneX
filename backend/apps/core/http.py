"""Response conventions: error envelope + pagination (FROZEN)."""
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

_CODE_BY_TYPE = {
    "Http404": "not_found",
    "PermissionDenied": "permission_denied",
    "NotAuthenticated": "auth_failed",
    "AuthenticationFailed": "auth_failed",
    "ValidationError": "validation_error",
    "MethodNotAllowed": "validation_error",
    "ParseError": "validation_error",
    "Throttled": "conflict",
    "APIException": "conflict",
}

_CODE_ALIASES = {
    "not_authenticated": "auth_failed",
    "authentication_failed": "auth_failed",
    "invalid": "validation_error",
    "parse_error": "validation_error",
    "method_not_allowed": "validation_error",
    "not_found": "not_found",
    "permission_denied": "permission_denied",
    "throttled": "conflict",
}


class OnexPagination(PageNumberPagination):
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 100


def error_response(code: str, message: str, status: int, details=None) -> Response:
    return Response(
        {"error": {"code": code, "message": message, "details": details}}, status=status
    )


def onex_exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is None:
        return None
    code = getattr(exc, "default_code", "") or _CODE_BY_TYPE.get(type(exc).__name__, "conflict")
    code = _CODE_ALIASES.get(code, code)
    detail = response.data
    if isinstance(detail, dict) and set(detail.keys()) == {"detail"}:
        message, details = str(detail["detail"]), None
    else:
        message, details = "Request failed.", detail
    return Response({"error": {"code": code, "message": message, "details": details}}, status=response.status_code)
