"""Auto-mount app URLs (FROZEN).

Top-level apps: /api/v1/<dir>/  unless the urls module defines `prefix = "x"` -> /api/v1/x/.
AI sub-apps:    /api/v1/ai/<dir>/
"""
from importlib import import_module
from pathlib import Path

from django.urls import include, path

APPS_ROOT = Path(__file__).resolve().parent.parent / "apps"


def api_urlpatterns() -> list:
    patterns = []
    for entry in sorted(APPS_ROOT.iterdir()):
        if not entry.is_dir() or entry.name.startswith("__"):
            continue
        if entry.name == "ai":
            for sub in sorted(entry.iterdir()):
                if sub.is_dir() and (sub / "urls.py").exists() and not sub.name.startswith("__"):
                    patterns.append(path(f"api/v1/ai/{sub.name}/", include(f"apps.ai.{sub.name}.urls")))
            continue
        if (entry / "urls.py").exists():
            module = f"apps.{entry.name}.urls"
            try:
                prefix = getattr(import_module(module), "prefix", entry.name)
            except Exception:
                prefix = entry.name
            patterns.append(path(f"api/v1/{prefix}/", include(module)))
    return patterns
