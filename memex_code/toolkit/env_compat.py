from __future__ import annotations

import os
from pathlib import Path


def env_get(name: str, default: str | None = None) -> str | None:
    return os.environ.get(name, default)


def project_config_dir(cwd: str | Path) -> str:
    return ".memex"


def project_config_path(cwd: str | Path, *parts: str | Path) -> Path:
    return Path(cwd) / ".memex" / Path(*parts)


def default_home() -> Path:
    env = env_get("MEMEX_HOME")
    if env:
        return Path(env).expanduser()
    return Path.home() / ".memex"
