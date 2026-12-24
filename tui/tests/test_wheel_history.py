# ==============================================================================
# 模块名称: 滚轮与历史键守卫回归测试
# 版本: v1.0.1-20261221193606
# 更新时间: 2026-12-21 19:36:06 UTC+8
# 总函数数: 4
# File Name: test_wheel_history.py
# File Path: /opt/memex-code/tui/tests/test_wheel_history.py
# 项目: memex-code
# 基于: pytest
# ------------------------------------------------------------------------------
# 函数清单:
# 1. test_history_key_by_mouse_mode() - auto/on 用 up/down，off 用 ctrl+p/ctrl+n
# 2. test_can_step_history_empty_or_current() - 空或等于当前项才允许翻历史
# 3. test_can_step_history_blocks_draft() - 有草稿不被覆盖
# 4. test_mouse_off_patch_only_in_off_mode() - auto 不置 _memexcode_mouse_off
# 技术栈: Python 3.11+, pytest
# 相关文件: tui/src/memex_code_tui/textual_input_compat.py, tui/src/memex_code_tui/app.py
# 变更日志:
#   v1.0.1-20261221193606 (2026-12-21 19:36:06 UTC+8) 新建
# ==============================================================================

from __future__ import annotations

from memex_code_tui import textual_input_compat as compat


def test_history_key_by_mouse_mode(monkeypatch) -> None:
    monkeypatch.delenv("MEMEX_MOUSE_REPORT", raising=False)
    monkeypatch.delenv("MEMEX_MOUSE_REPORT", raising=False)
    assert compat.is_history_key("up") is True
    assert compat.is_history_key("ctrl+p") is False
    monkeypatch.setenv("MEMEX_MOUSE_REPORT", "off")
    assert compat.is_history_key("up") is False
    assert compat.is_history_key("ctrl+p") is True
    assert compat.is_history_key("ctrl+n") is True
    monkeypatch.setenv("MEMEX_MOUSE_REPORT", "on")
    assert compat.is_history_key("up") is True


def test_can_step_history_empty_or_current() -> None:
    assert compat.can_step_history("", "old command") is True
    assert compat.can_step_history("old command", "old command") is True


def test_can_step_history_blocks_draft() -> None:
    assert compat.can_step_history("my draft", "old command") is False


def test_mouse_off_patch_only_in_off_mode(monkeypatch) -> None:
    monkeypatch.delenv("MEMEX_MOUSE_REPORT", raising=False)
    monkeypatch.delenv("MEMEX_MOUSE_REPORT", raising=False)
    import textual.drivers.linux_driver as ld
    monkeypatch.delattr(ld, "_memexcode_mouse_off", raising=False)
    compat._install_mouse_off()
    assert getattr(ld, "_memexcode_mouse_off", False) is False
    monkeypatch.setenv("MEMEX_MOUSE_REPORT", "off")
    compat._install_mouse_off()
    assert getattr(ld, "_memexcode_mouse_off", False) is True
