"""Celery app — configured from env directly (import-order safe).

Loaded via config/__init__.py BEFORE Django settings finish importing,
so it must never touch django.conf.settings. Behavior contract unchanged:
CELERY_EAGER=1 (default) -> tasks run synchronously; CELERY_EAGER=0 + REDIS_URL -> real broker.
"""
import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.base")

app = Celery("onex")
EAGER = os.getenv("CELERY_EAGER", "1") == "1"
app.conf.task_always_eager = EAGER
# celery 5.7 eager mode still opens a producer connection: use the in-memory
# transport when eager so dev/tests need no Redis. Real mode uses Redis.
app.conf.broker_url = "memory://" if EAGER else os.getenv("REDIS_URL", "redis://localhost:6379/0")
app.conf.task_eager_propagates = False
app.autodiscover_tasks()
