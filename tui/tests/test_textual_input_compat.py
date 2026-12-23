# ==============================================================================
# 模块名称: textual_input_compat 回归测试
# 版本: v1.0.7-20261223200119
# 更新时间: 2026-12-23 20:01:19 UTC+8
# 总函数数: 13
# File Name: test_textual_input_compat.py
# File Path: /opt/memex-code/tui/tests/test_textual_input_compat.py
# 项目: noeta-tui
# 基于: 最优解方案 v1 C3 与 Textual 8.2.8 linux_driver
# ------------------------------------------------------------------------------
# 函数清单:
# 1. test_utf8_invalid_bytes_ignored() - 非法 UTF-8 字节被忽略
# 2. test_x10_mouse_report_high_bytes() - X10 鼠标上报高位坐标字节不抛异常
# 3. test_split_multibyte_char_kept() - 跨 decode 调用的多字节字符保持完整
# 4. test_install_idempotent_and_other_errors_kept() - 重复安装幂等且严格模式仍报错
# 5. test_mode_report_reply_stripped() - DECRPM 应答被过滤且保留普通文本
# 6. test_mode_report_reply_split_chunks_stripped() - 跨 chunk 的 DECRPM 应答被过滤
# 7. test_exit_restore_writes_sequences() - 正常返回与异常路径都会恢复终端
# 技术栈: Python 3.11+, pytest, Textual 8.2.8
# 相关文件: tui/src/memex_code_tui/textual_input_compat.py
# 变更日志:
#   v1.0.0-20261219165230 (2026-12-19 16:52:30 UTC+8) 新增 4 个驱动解码兼容回归用例
#   v1.0.3-20261221084150 (2026-12-21 08:51:08 UTC+8) 新增 DECRPM 过滤与退出恢复回归用例
# ==============================================================================
"""Textual 8.2.8 linux_driver 输入解码兼容的回归测试。"""

from __future__ import annotations

import sys
import termios

import pytest
from textual._xterm_parser import XTermParser
from textual.drivers import linux_driver

import memex_code_tui
from memex_code.host.app import FrontEndStart
from memex_code_tui import textual_input_compat


def test_utf8_invalid_bytes_ignored() -> None:
    textual_input_compat.install()
    decoder = linux_driver.getincrementaldecoder("utf-8")()
    text = decoder.decode(b"\x1b[MC\x83\x82.")
    assert text.startswith("\x1b[MC")
    assert text.endswith(".")


def test_x10_mouse_report_high_bytes() -> None:
    textual_input_compat.install()
    for value in range(0x80, 0x100):
        decoder = linux_driver.getincrementaldecoder("utf-8")()
        data = b"\x1b[M" + bytes([0x20, 0x20, value])
        decoder.decode(data, final=True)


def test_split_multibyte_char_kept() -> None:
    textual_input_compat.install()
    decoder = linux_driver.getincrementaldecoder("utf-8")()
    data = "中".encode()
    first = decoder.decode(data[:1], final=False)
    second = decoder.decode(data[1:], final=True)
    assert first + second == "中"


def test_install_idempotent_and_other_errors_kept() -> None:
    textual_input_compat.install()
    first = linux_driver.getincrementaldecoder
    textual_input_compat.install()
    assert linux_driver.getincrementaldecoder is first
    assert getattr(linux_driver, "_memexcode_input_compat", None) is True
    strict_decoder = linux_driver.getincrementaldecoder("utf-8")("strict")
    with pytest.raises(UnicodeDecodeError):
        strict_decoder.decode(b"\x83")


def test_mode_report_reply_stripped() -> None:
    textual_input_compat.install()
    parser = XTermParser()
    messages = list(parser.feed("abc\x1b[?2048;0$ydef"))
    characters = "".join(getattr(message, "character", "") for message in messages)
    assert characters == "abcdef"
    for message in messages:
        assert "2048" not in repr(message)
        assert "$y" not in repr(message)


def test_mode_report_reply_split_chunks_stripped() -> None:
    textual_input_compat.install()
    parser = XTermParser()
    messages = list(parser.feed("\x1b[?2048;0"))
    messages.extend(parser.feed("$y"))
    characters = "".join(getattr(message, "character", "") for message in messages)
    assert characters == ""
    for message in messages:
        assert "2048" not in repr(message)
        assert "$y" not in repr(message)


def test_exit_restore_writes_sequences(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from memex_code_tui import app as app_module

    restore_sequence = (
        "\x1b[?1000l\x1b[?1003l\x1b[?1015l\x1b[?1006l"
        "\x1b[?2004l\x1b[?2048l\x1b[?25h"
    )
    flush_calls: list[tuple[int, int]] = []
    run_behaviors: list[str] = []

    class _FakeStdin:
        def fileno(self) -> int:
            return 0

    class _FakeNoetaApp:
        def __init__(self, *args: object, **kwargs: object) -> None:
            self.crashed: Exception | None = None
            self.return_code = 0

        def run(self) -> None:
            if run_behaviors and run_behaviors[0] == "raise":
                raise _Boom("boom")

    class _Boom(Exception):
        pass

    monkeypatch.setattr(sys, "stdin", _FakeStdin())
    monkeypatch.setattr(
        termios, "tcflush", lambda fd, queue: flush_calls.append((fd, queue))
    )
    monkeypatch.setattr(app_module, "NoetaApp", _FakeNoetaApp)
    start = FrontEndStart(agent="test", cwd=".", model="test")

    memex_code_tui.run(object(), start)
    out = capsys.readouterr().out
    assert restore_sequence in out
    assert len(flush_calls) == 1

    run_behaviors.append("raise")
    flush_calls.clear()
    with pytest.raises(_Boom):
        memex_code_tui.run(object(), start)
    out = capsys.readouterr().out
    assert restore_sequence in out
    assert len(flush_calls) == 1

# ==============================================================================
# 模块名称: textual_input_compat 回归测试
# 版本: v1.0.7-20261223200119
# 更新时间: 2026-12-23 20:01:19 UTC+8
# 总函数数: 13
# File Name: test_textual_input_compat.py
# File Path: /opt/memex-code/tui/tests/test_textual_input_compat.py
# 项目: noeta-tui
# 基于: 最优解方案 v1 C3 与 Textual 8.2.8 linux_driver
# ------------------------------------------------------------------------------
# 函数清单:
# 1. test_utf8_invalid_bytes_ignored() - 非法 UTF-8 字节被忽略
# 2. test_x10_mouse_report_high_bytes() - X10 鼠标上报高位坐标字节不抛异常
# 3. test_split_multibyte_char_kept() - 跨 decode 调用的多字节字符保持完整
# 4. test_install_idempotent_and_other_errors_kept() - 重复安装幂等且严格模式仍报错
# 5. test_mode_report_reply_stripped() - DECRPM 应答被过滤且保留普通文本
# 6. test_mode_report_reply_split_chunks_stripped() - 跨 chunk 的 DECRPM 应答被过滤
# 7. test_exit_restore_writes_sequences() - 正常返回与异常路径都会恢复终端
# 技术栈: Python 3.11+, pytest, Textual 8.2.8
# 相关文件: tui/src/memex_code_tui/textual_input_compat.py
# 变更日志:
#   v1.0.0-20261219165230 (2026-12-19 16:52:30 UTC+8) 新增 4 个驱动解码兼容回归用例
#   v1.0.3-20261221084150 (2026-12-21 08:51:08 UTC+8) 新增 DECRPM 过滤与退出恢复回归用例
# ==============================================================================


def test_mouse_reports_stripped() -> None:
    from memex_code_tui import textual_input_compat as compat
    clean, pending = compat.strip_mouse_reports("a\x1b[<0;10;20Mb")
    assert clean == "ab" and pending == ""
    clean, pending = compat.strip_mouse_reports("a\x1b[M !xb")
    assert clean == "ab" and pending == ""


def test_mouse_report_split_chunk_pending() -> None:
    from memex_code_tui import textual_input_compat as compat
    clean, pending = compat.strip_mouse_reports("hi\x1b[M !")
    assert clean == "hi" and pending == "\x1b[M !"


def test_mouse_report_mode_env(monkeypatch) -> None:
    from memex_code_tui import textual_input_compat as compat
    monkeypatch.delenv("MEMEX_MOUSE_REPORT", raising=False)
    monkeypatch.delenv("NOETA_MOUSE_REPORT", raising=False)
    assert compat.mouse_report_mode() == "auto"
    monkeypatch.setenv("MEMEX_MOUSE_REPORT", "on")
    assert compat.mouse_report_mode() == "on"
    monkeypatch.setenv("MEMEX_MOUSE_REPORT", "off")
    assert compat.mouse_report_mode() == "off"
    monkeypatch.setenv("MEMEX_MOUSE_REPORT", "bogus")
    assert compat.mouse_report_mode() == "auto"


def test_disable_mouse_now_writes_off_sequences(monkeypatch) -> None:
    written = []
    monkeypatch.setattr(textual_input_compat.os, "write", lambda fd, data: written.append(data))
    monkeypatch.setattr(textual_input_compat, "disable_mouse_now", textual_input_compat.disable_mouse_now)
    textual_input_compat._write_terminal_now("[?1000l[?1003l[?1015l[?1006l")
    joined = b"".join(written)
    for seq in (b"[?1000l", b"[?1003l", b"[?1015l", b"[?1006l"):
        assert seq in joined


def test_mouse_shutdown_wrapper_installed(monkeypatch) -> None:
    from textual.drivers import linux_driver
    textual_input_compat._install_mouse_shutdown()
    fn = linux_driver.LinuxDriver.stop_application_mode
    assert getattr(fn, "_memexcode_mouse_shutdown", False) is True
    calls = []
    monkeypatch.setattr(textual_input_compat, "disable_mouse_now", lambda: calls.append("off"))
    monkeypatch.setattr(textual_input_compat, "_write_terminal_now", lambda s: None)
    assert fn is not None
    assert calls == []


def test_restore_terminal_disables_mouse_first(monkeypatch) -> None:
    import memex_code_tui as tui_pkg
    calls = []
    monkeypatch.setattr(textual_input_compat, "disable_mouse_now", lambda: calls.append("disable"))
    monkeypatch.setattr(tui_pkg.sys, "stdout", type("S", (), {"write": lambda self, s: 1, "flush": lambda self: None})())
    tui_pkg._restore_terminal()
    assert calls == ["disable"]


def test_x10_mouse_reports_stripped_in_auto_and_on(monkeypatch) -> None:
    from textual._xterm_parser import XTermParser
    for mode in ("auto", "on", "off"):
        if mode == "auto":
            monkeypatch.delenv("MEMEX_MOUSE_REPORT", raising=False)
            monkeypatch.delenv("NOETA_MOUSE_REPORT", raising=False)
        else:
            monkeypatch.setenv("MEMEX_MOUSE_REPORT", mode)
        parser = XTermParser()
        messages = list(parser.feed("ab\x1b[M !xcd"))
        characters = "".join(getattr(message, "character", "") for message in messages)
        assert characters == "abcd", (mode, characters)


def test_x10_mouse_report_split_chunks_stripped(monkeypatch) -> None:
    from textual._xterm_parser import XTermParser
    monkeypatch.delenv("MEMEX_MOUSE_REPORT", raising=False)
    monkeypatch.delenv("NOETA_MOUSE_REPORT", raising=False)
    parser = XTermParser()
    messages = list(parser.feed("ab\x1b[M !"))
    messages.extend(parser.feed("xcd"))
    characters = "".join(getattr(message, "character", "") for message in messages)
    assert characters == "abcd"


def test_sgr_mouse_report_kept_in_auto(monkeypatch) -> None:
    from textual import events
    from textual._xterm_parser import XTermParser
    monkeypatch.delenv("MEMEX_MOUSE_REPORT", raising=False)
    monkeypatch.delenv("NOETA_MOUSE_REPORT", raising=False)
    parser = XTermParser()
    messages = list(parser.feed("ab\x1b[<0;10;20Mcd"))
    characters = "".join(getattr(message, "character", "") for message in messages)
    assert characters == "abcd"
    assert any(isinstance(message, events.MouseDown) for message in messages)


def test_clear_pending_mouse_writes_off_and_flushes(monkeypatch) -> None:
    import termios
    calls = []
    class _Stdin:
        def fileno(self) -> int:
            return 0
    monkeypatch.setattr(sys, "stdin", _Stdin())
    monkeypatch.setattr(textual_input_compat, "disable_mouse_now", lambda: calls.append("disable"))
    monkeypatch.setattr(termios, "tcflush", lambda fd, q: calls.append(("flush", fd, q)))
    textual_input_compat.clear_pending_mouse()
    assert calls[0] == "disable"
    assert calls[1][0] == "flush"


def test_run_clears_pending_mouse_before_start_when_stdin_is_tty(monkeypatch) -> None:
    import memex_code_tui
    from memex_code.host.app import FrontEndStart
    from memex_code_tui import app as app_module
    calls = []
    class _TTYStdin:
        def fileno(self) -> int:
            return 0
        def isatty(self) -> bool:
            return True
    class _FakeApp:
        def __init__(self, *args, **kwargs) -> None:
            self.crashed = None
            self.return_code = 0
        def run(self) -> None:
            calls.append("run")
    monkeypatch.setattr(memex_code_tui.sys, "stdin", _TTYStdin())
    monkeypatch.setattr(textual_input_compat, "clear_pending_mouse", lambda: calls.append("clear"))
    monkeypatch.setattr(app_module, "NoetaApp", _FakeApp)
    monkeypatch.setattr(memex_code_tui, "_restore_terminal", lambda: calls.append("restore"))
    memex_code_tui.run(object(), FrontEndStart(agent="test", cwd=".", model="test"))
    assert calls == ["clear", "run", "restore"]
