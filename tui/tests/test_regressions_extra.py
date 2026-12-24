# ==============================================================================
# 模块名称: TUI 三类回归补充测试
# 版本: v1.0.1-20261222084518
# 更新时间: 2026-12-22 08:45:18 UTC+8
# 总函数数: 3
# File Name: test_regressions_extra.py
# File Path: /opt/memex-code/tui/tests/test_regressions_extra.py
# 项目: memex-tui
# 基于: P2A-2B1b 门1 F-06 / 门3 C7
# ------------------------------------------------------------------------------
# 函数清单:
# 1. test_invalid_bytes_ignored()
# 2. test_split_multibyte_char_kept()
# 3. test_mouse_reports_removed_and_split_pending()
# 技术栈: Python 3.11+, pytest, Textual 8.x
# 相关文件: tui/src/memex_code_tui/textual_input_compat.py
# ==============================================================================
"""TUI 输入三类回归补充：非法字节、拆分多字节、鼠标乱码。"""

from __future__ import annotations

from textual.drivers import linux_driver

from memex_code_tui import textual_input_compat


def test_invalid_bytes_ignored() -> None:
    textual_input_compat.install()
    decoder = linux_driver.getincrementaldecoder("utf-8")()
    text = decoder.decode(b"\x1b[MC\xff\xfeok")
    assert text.endswith("ok")


def test_split_multibyte_char_kept() -> None:
    textual_input_compat.install()
    decoder = linux_driver.getincrementaldecoder("utf-8")()
    data = "中".encode()
    first = decoder.decode(data[:1])
    second = decoder.decode(data[1:], final=True)
    assert first + second == "中"


def test_mouse_reports_removed_and_split_pending() -> None:
    clean, pending = textual_input_compat.strip_mouse_reports("\x1b[<0;10;20Mhi")
    assert clean == "hi"
    assert pending == ""
    clean2, pending2 = textual_input_compat.strip_mouse_reports("\x1b[M   ")
    assert clean2 == ""
    assert pending2 == ""
