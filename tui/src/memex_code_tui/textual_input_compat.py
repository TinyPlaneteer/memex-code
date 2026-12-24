# ==============================================================================
# 模块名称: textual_input_compat 输入解码兼容模块
# 版本: v1.0.7-20261223200119
# 更新时间: 2026-12-23 20:01:19 UTC+8
# 总函数数: 7
# File Name: textual_input_compat.py
# File Path: /opt/memex-code/tui/src/memex_code_tui/textual_input_compat.py
# 项目: memex-tui
# 基于: 最优解方案 v1 C1 与 Textual 8.2.8 linux_driver
# ------------------------------------------------------------------------------
# 函数清单:
# 1. _install_parser_compat() - 包装 XTermParser.feed，过滤 CSI DECRPM 应答并处理跨 chunk 拆分
# 2. install() - 安装 stdin 增量解码器、XTermParser 兼容包装与鼠标上报开关
# 3. strip_mouse_reports() - 过滤 SGR 与 X10 鼠标上报序列并返回待续尾部
# 4. mouse_report_mode() - 读取 MEMEX_MOUSE_REPORT（on/off/auto）
# 5. startup_diagnostics() - 启动期 LANG/TERM 诊断一行
# 6. is_history_key() - 按鼠标开关模式判定历史键（on/auto 用 up/down，off 用 ctrl+p/ctrl+n）
# 7. can_step_history() - 输入框为空或等于当前历史项时才允许翻历史
# 技术栈: Python 3.11+, Textual 8.2.8
# 相关文件: tui/src/memex_code_tui/app.py, tui/tests/test_textual_input_compat.py
# 变更日志:
#   v1.0.0-20261219165230 (2026-12-19 16:52:30 UTC+8) 新增最小运行时兼容，忽略非法 UTF-8 字节
#   v1.0.4-20261221190301 (2026-12-21 08:51:08 UTC+8) 过滤 CSI DECRPM 应答并处理跨 chunk 拆分
# ==============================================================================
"""Textual 8.2.8 linux_driver 对 stdin 使用严格 UTF-8 解码：遇到 X10 鼠标上报
（ESC [ M 后跟大于等于 0x80 的坐标字节）会抛出 UnicodeDecodeError。本模块做
最小运行时兼容，不修改 Textual 源码，在保留严格行为之外忽略此类非法字节。
同时过滤终端回送的 CSI DECRPM 应答（ESC [ ? ... $ y），避免进入输入组件。"""

from __future__ import annotations

import codecs
import os
import re
from typing import Any

_C_DECRPM_REPLY = re.compile(r"\x1b\[\?[0-9;]+\$y")
_C_DECRPM_INCOMPLETE_TAIL = re.compile(r"\x1b\[\?[0-9;]*\$?$")
_C_MOUSE_SGR = re.compile(r"\x1b\[<[0-9;]+[Mm]")
_C_MOUSE_X10_HEAD = "\x1b[M"
_C_MOUSE_X10_INCOMPLETE = re.compile(r"\x1b\[M.{0,2}$")


def strip_mouse_reports(text: str) -> tuple[str, str]:
    """Remove SGR and X10 mouse reports; return (clean_text, pending_tail)."""
    text = _C_MOUSE_SGR.sub("", text)
    out: list[str] = []
    i = 0
    n = len(text)
    while True:
        j = text.find(_C_MOUSE_X10_HEAD, i)
        if j < 0:
            out.append(text[i:])
            break
        out.append(text[i:j])
        end = j + 3 + 3
        if end <= n:
            i = end
            continue
        return "".join(out), text[j:]
    clean = "".join(out)
    m = _C_MOUSE_X10_INCOMPLETE.search(clean)
    if m is not None:
        return clean[: m.start()], m.group(0)
    return clean, ""


def strip_x10_reports(text: str) -> tuple[str, str]:
    """Remove X10 mouse reports (ESC [ M + 3 bytes); return (clean, pending)."""
    out: list[str] = []
    i = 0
    n = len(text)
    while True:
        j = text.find(_C_MOUSE_X10_HEAD, i)
        if j < 0:
            out.append(text[i:])
            break
        out.append(text[i:j])
        end = j + 3 + 3
        if end <= n:
            i = end
            continue
        return "".join(out), text[j:]
    clean = "".join(out)
    m = _C_MOUSE_X10_INCOMPLETE.search(clean)
    if m is not None:
        return clean[: m.start()], m.group(0)
    return clean, ""


def mouse_report_mode() -> str:
    """Return on / off / auto for MEMEX_MOUSE_REPORT (legacy MEMEX_* fallback)."""
    raw = ""
    try:
        from memex_code.toolkit.env_compat import env_get
        raw = env_get("MEMEX_MOUSE_REPORT", "") or ""
    except Exception:  # noqa: BLE001
        raw = ""
    value = str(raw).strip().lower()
    if value in ("on", "off"):
        return value
    return "auto"


def _install_mouse_off() -> None:
    """Disable Textual driver mouse tracking only when mouse_report_mode() == "off"."""
    if mouse_report_mode() != "off":
        return
    try:
        from textual.drivers import linux_driver
    except Exception:  # noqa: BLE001
        return
    if getattr(linux_driver, "_memexcode_mouse_off", False):
        return
    for obj in list(vars(linux_driver).values()):
        if not isinstance(obj, type):
            continue
        for name in ("_enable_mouse_support", "_enable_mouse_pixels"):
            fn = getattr(obj, name, None)
            if callable(fn) and not getattr(fn, "_memexcode_mouse_noop", False):
                def _noop(self, *a, _fn=fn, **k):
                    return None
                _noop._memexcode_mouse_noop = True
                setattr(obj, name, _noop)
    linux_driver._memexcode_mouse_off = True


def is_history_key(key: str) -> bool:
    """History keys: up/down when mouse tracking is on; ctrl+p/ctrl+n when off."""
    if mouse_report_mode() == "off":
        return key in ("ctrl+p", "ctrl+n")
    return key in ("up", "down")


def can_step_history(text: str, current: str) -> bool:
    """Allow recall when the box is empty or holds the current history entry."""
    stripped = text.strip()
    return stripped == "" or stripped == current.strip()


def startup_diagnostics() -> str:
    """Return one non-blocking warning line for non-UTF-8 locale or TERM=dumb."""
    lang = os.environ.get("LC_ALL") or os.environ.get("LC_CTYPE") or os.environ.get("LANG") or ""
    term = (os.environ.get("TERM") or "").strip().lower()
    problems = []
    if not lang:
        problems.append("LANG/LC_ALL 未设置")
    elif "utf-8" not in lang.lower() and "utf8" not in lang.lower():
        problems.append("locale 非 UTF-8")
    if term == "dumb":
        problems.append("TERM=dumb")
    if not problems:
        return ""
    return ("memex: 终端环境提示：" + "；".join(problems)
            + "。建议 UTF-8 locale 与 xterm-256color；不影响启动。")


# 函数名称: _install_parser_compat
# 功能: 包装 XTermParser.feed，过滤 CSI DECRPM 应答并处理跨 chunk 拆分
# 参数: 无
# 返回: None
# 调用方: install()
def _install_parser_compat() -> None:
    """包装 XTermParser.feed，过滤 CSI DECRPM 应答并处理跨 chunk 拆分。"""
    try:
        from textual import _xterm_parser
    except Exception:  # noqa: BLE001
        return
    parser_cls = getattr(_xterm_parser, "XTermParser", None)
    if parser_cls is None:
        return
    if getattr(parser_cls, "_memexcode_input_compat_parser", False) is True:
        return
    original_feed = parser_cls.feed

    def compat_feed(self: Any, data: str) -> Any:
        pending = getattr(self, "_memexcode_input_pending_tail", "")
        combined = pending + data
        combined = _C_DECRPM_REPLY.sub("", combined)
        mouse_off = mouse_report_mode() == "off"
        if mouse_off:
            combined, mouse_tail = strip_mouse_reports(combined)
        else:
            combined, mouse_tail = strip_x10_reports(combined)
        tail_match = _C_DECRPM_INCOMPLETE_TAIL.search(combined)
        if tail_match is not None:
            self._memexcode_input_pending_tail = tail_match.group(0) + mouse_tail
            combined = combined[: tail_match.start()]
        else:
            self._memexcode_input_pending_tail = mouse_tail
        if not combined:
            return []
        return original_feed(self, combined)

    parser_cls.feed = compat_feed
    parser_cls._memexcode_input_compat_parser = True
# 函数结束: _install_parser_compat


# 函数名称: install
# 功能: 为 linux_driver stdin 增量解码器与 XTermParser 安装幂等兼容包装
# 参数: 无
# 返回: None
# 调用方: memex_code_tui.app 模块加载时
def _write_terminal_now(text: str) -> None:
    """Write text synchronously to the real terminal (stderr fd first), swallowing errors."""
    import sys
    fds: list[int] = []
    err = getattr(sys, "__stderr__", None)
    if err is not None and hasattr(err, "fileno"):
        try:
            fds.append(err.fileno())
        except (OSError, ValueError):
            pass
    if not fds:
        try:
            fds.append(sys.stdout.fileno())
        except (OSError, ValueError, AttributeError):
            pass
    data = text.encode("ascii", "ignore")
    for fd in fds:
        try:
            os.write(fd, data)
        except OSError:
            pass
    try:
        import termios
    except ImportError:
        return
    for fd in fds:
        try:
            termios.tcdrain(fd)
        except (OSError, termios.error):
            pass


def disable_mouse_now() -> None:
    """Disable terminal mouse reporting synchronously (before tty ECHO is restored)."""
    _write_terminal_now("[?1000l[?1003l[?1015l[?1006l")


def clear_pending_mouse() -> None:
    """Disable terminal mouse reporting and drop buffered reports at TUI start."""
    disable_mouse_now()
    try:
        import sys
        import termios
        termios.tcflush(sys.stdin.fileno(), termios.TCIFLUSH)
    except Exception:  # noqa: BLE001
        pass


def _install_mouse_shutdown() -> None:
    """Wrap LinuxDriver.stop_application_mode so mouse-off runs before tty restore."""
    try:
        from textual.drivers import linux_driver
    except ImportError:
        return
    cls = getattr(linux_driver, "LinuxDriver", None)
    if cls is None:
        return
    orig = getattr(cls, "stop_application_mode", None)
    if not callable(orig) or getattr(orig, "_memexcode_mouse_shutdown", False):
        return

    def _stop_application_mode(self: Any, *args: Any, **kwargs: Any) -> Any:
        disable_mouse_now()
        return orig(self, *args, **kwargs)

    _stop_application_mode._memexcode_mouse_shutdown = True
    cls.stop_application_mode = _stop_application_mode


def install() -> None:
    """为 textual.drivers.linux_driver 的 stdin 增量解码器安装兼容包装。"""
    _install_parser_compat()
    try:
        from textual.drivers import linux_driver
    except ImportError:
        return
    _install_mouse_off()
    _install_mouse_shutdown()
    if getattr(linux_driver, "_memexcode_input_compat", False) is True:
        return
    original = getattr(linux_driver, "getincrementaldecoder", None)
    if not callable(original):
        raise AssertionError("linux_driver.getincrementaldecoder 不存在或不可调用")

    def compat_getincrementaldecoder(*args: Any, **kwargs: Any) -> Any:
        encoding = args[0] if args else kwargs.get("encoding", "utf-8")
        extra_call_args = len(args) > 1 or any(key not in ("encoding",) for key in kwargs)
        cls = original(encoding)
        normalized = encoding
        if isinstance(encoding, str):
            try:
                normalized = codecs.lookup(encoding).name
            except LookupError:
                normalized = encoding
        if normalized == "utf-8" and not extra_call_args:
            def factory(*factory_args: Any, **factory_kwargs: Any) -> Any:
                if not factory_args and "errors" not in factory_kwargs:
                    return cls(errors="ignore")
                return cls(*factory_args, **factory_kwargs)
            return factory
        return cls

    linux_driver.getincrementaldecoder = compat_getincrementaldecoder
    linux_driver._memexcode_input_compat = True
# 函数结束: install


# ==============================================================================
# 模块名称: textual_input_compat 输入解码兼容模块
# 版本: v1.0.7-20261223200119
# 更新时间: 2026-12-23 20:01:19 UTC+8
# 总函数数: 7
# File Name: textual_input_compat.py
# File Path: /opt/memex-code/tui/src/memex_code_tui/textual_input_compat.py
# 项目: memex-tui
# 基于: 最优解方案 v1 C1 与 Textual 8.2.8 linux_driver
# ------------------------------------------------------------------------------
# 函数清单:
# 1. _install_parser_compat() - 包装 XTermParser.feed，过滤 CSI DECRPM 应答并处理跨 chunk 拆分
# 2. install() - 安装 stdin 增量解码器与 XTermParser 兼容包装
# 技术栈: Python 3.11+, Textual 8.2.8
# 相关文件: tui/src/memex_code_tui/app.py, tui/tests/test_textual_input_compat.py
# 变更日志:
#   v1.0.0-20261219165230 (2026-12-19 16:52:30 UTC+8) 新增最小运行时兼容，忽略非法 UTF-8 字节
#   v1.0.4-20261221190301 (2026-12-21 08:51:08 UTC+8) 过滤 CSI DECRPM 应答并处理跨 chunk 拆分
# ==============================================================================
