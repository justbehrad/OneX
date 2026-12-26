"""Frozen middleware wrappers.

Shared settings never reference app middleware directly (apps appear over time);
each wrapper lazily binds its implementation and degrades to a no-op when absent.
"""
from importlib import import_module


class TenantContextMiddleware:
    """Delegates to apps.tenancy.middleware.TenantContextMiddleware (W1/A2)."""

    def __init__(self, get_response):
        self.get_response = get_response
        self._impl = None
        try:
            module = import_module("apps.tenancy.middleware")
            self._impl = module.TenantContextMiddleware(get_response)
        except ModuleNotFoundError:
            pass

    def __call__(self, request):
        if self._impl is None:
            return self.get_response(request)
        return self._impl(request)


class RequestLogMiddleware:
    """Delegates to apps.observe.middleware.RequestLogMiddleware (W4/D3)."""

    def __init__(self, get_response):
        self.get_response = get_response
        self._impl = None
        try:
            module = import_module("apps.observe.middleware")
            self._impl = module.RequestLogMiddleware(get_response)
        except ModuleNotFoundError:
            pass

    def __call__(self, request):
        if self._impl is None:
            return self.get_response(request)
        return self._impl(request)
