"""Request-scoped tenant/actor context shared by managers, services and the event bus."""
from contextvars import ContextVar

_current_tenant = ContextVar("onex_current_tenant", default=None)
_current_actor = ContextVar("onex_current_actor", default=None)
_correlation_id = ContextVar("onex_correlation_id", default=None)


def set_current_tenant(tenant) -> None:
    _current_tenant.set(tenant)


def get_current_tenant():
    return _current_tenant.get()


def set_current_actor(actor) -> None:
    _current_actor.set(actor)


def get_current_actor():
    return _current_actor.get()


def set_correlation_id(value) -> None:
    _correlation_id.set(value)


def get_correlation_id():
    return _correlation_id.get()
