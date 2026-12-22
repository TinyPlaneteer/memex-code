# ==============================================================================
# 模块名称: env_compat 兼容层回归测试
# 版本: v1.0.1-20261222084518
# 更新时间: 2026-12-22 08:45:18 UTC+8
# 总函数数: 8
# File Name: test_env_compat.py
# File Path: /opt/memex-code/tests/toolkit/test_env_compat.py
# 项目: noeta
# 基于: P2A-2B1b 门1 F-06 / 门2 / 门3 C6
# ------------------------------------------------------------------------------
# 函数清单:
# 1. test_env_get_memex_wins_over_noeta()
# 2. test_env_get_default_when_missing()
# 3. test_env_get_plain_name_untouched()
# 4. test_project_config_dir_defaults_to_memex()
# 5. test_project_config_dir_falls_back_to_noeta()
# 6. test_project_config_path_join()
# 7. test_default_home_uses_env_with_memex_precedence()
# 8. test_default_home_prefers_memex_and_falls_back_to_noeta()
# 技术栈: Python 3.11+, pytest
# 相关文件: noeta/toolkit/env_compat.py
# ==============================================================================
"""env_compat 环境与目录兼容辅助的回归测试。"""

from __future__ import annotations

from pathlib import Path

from memex_code.toolkit.env_compat import (
    default_home,
    env_get,
    project_config_dir,
    project_config_path,
)


def test_env_get_memex_wins_over_noeta(monkeypatch) -> None:
    monkeypatch.setenv("NOETA_PROVIDER", "legacy")
    monkeypatch.setenv("MEMEX_PROVIDER", "new")
    assert env_get("NOETA_PROVIDER") == "new"


def test_env_get_default_when_missing(monkeypatch) -> None:
    monkeypatch.delenv("NOETA_MODEL", raising=False)
    monkeypatch.delenv("MEMEX_MODEL", raising=False)
    assert env_get("NOETA_MODEL", "fallback") == "fallback"


def test_env_get_plain_name_untouched(monkeypatch) -> None:
    monkeypatch.setenv("HOME", "/tmp/h")
    assert env_get("HOME") == "/tmp/h"


def test_project_config_dir_defaults_to_memex(tmp_path: Path) -> None:
    assert project_config_dir(tmp_path) == ".memex"


def test_project_config_dir_falls_back_to_noeta(tmp_path: Path) -> None:
    (tmp_path / ".noeta").mkdir()
    assert project_config_dir(tmp_path) == ".noeta"
    (tmp_path / ".memex").mkdir()
    assert project_config_dir(tmp_path) == ".memex"


def test_project_config_path_join(tmp_path: Path) -> None:
    (tmp_path / ".noeta").mkdir()
    assert project_config_path(tmp_path, "settings.json") == tmp_path / ".noeta" / "settings.json"


def test_default_home_uses_env_with_memex_precedence(tmp_path: Path, monkeypatch) -> None:
    old = tmp_path / "old-home"
    new = tmp_path / "new-home"
    monkeypatch.setenv("NOETA_HOME", str(old))
    assert default_home() == old
    monkeypatch.setenv("MEMEX_HOME", str(new))
    assert default_home() == new


def test_default_home_prefers_memex_and_falls_back_to_noeta(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.delenv("MEMEX_HOME", raising=False)
    monkeypatch.delenv("NOETA_HOME", raising=False)
    monkeypatch.setenv("HOME", str(tmp_path))
    assert default_home() == tmp_path / ".memex"
    (tmp_path / ".memex").mkdir()
    assert default_home() == tmp_path / ".memex"
    (tmp_path / ".memex").rmdir()
    (tmp_path / ".noeta").mkdir()
    assert default_home() == tmp_path / ".noeta"
