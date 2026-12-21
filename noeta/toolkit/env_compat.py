"""Compatibility helpers for Memex Code's renamed environment and home places.

New names win; legacy noeta names are read as a fallback. Nothing is moved or
deleted automatically.
"""

from __future__ import annotations

import os
from pathlib import Path


def env_get(name: str, default: str | None = None) -> str | None:
    """Read ``NOETA_*`` with its new ``MEMEX_*`` twin taking precedence."""
    if name.startswith("NOETA_"):
        value = os.environ.get("MEMEX_" + name[len("NOETA_"):])
        if value is not None:
            return value
    return os.environ.get(name, default)


def project_config_dir(cwd: str | Path) -> str:
    """Project config directory name: .memex primary, legacy .noeta fallback.

    A project that already has .noeta and no .memex keeps using .noeta so its
    configuration is not split; nothing is moved or deleted automatically.
    """
    base = Path(cwd)
    if (base / ".memex").exists() or not (base / ".noeta").exists():
        return ".memex"
    return ".noeta"


def project_config_path(cwd: str | Path, *parts: str | Path) -> Path:
    """Path under the project's config directory (see project_config_dir)."""
    return Path(cwd) / project_config_dir(cwd) / Path(*parts)


def default_home() -> Path:
    """The home directory: MEMEX_HOME / NOETA_HOME; otherwise ~/.memex, or an
    existing ~/.noeta when ~/.memex does not exist yet (read-only fallback)."""
    env = env_get("NOETA_HOME")
    if env:
        return Path(env).expanduser()
    new = Path.home() / ".memex"
    old = Path.home() / ".noeta"
    if new.exists() or not old.exists():
        return new
    return old
