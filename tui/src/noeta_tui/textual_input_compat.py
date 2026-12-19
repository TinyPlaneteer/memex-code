# ==============================================================================
# 模块名称: textual_input_compat 输入解码兼容模块
# 版本: v1.0.2-20261219234330
# 更新时间: 2026-12-19 23:43:30 UTC+8
# 总函数数: 2
# File Name: textual_input_compat.py
# File Path: /opt/memex-code/tui/src/noeta_tui/textual_input_compat.py
# 项目: noeta-tui
# 基于: 最优解方案 v1 C1 与 Textual 8.2.8 linux_driver
# ------------------------------------------------------------------------------
# 函数清单:
# 1. _install_parser_compat() - 包装 XTermParser.feed，过滤 CSI DECRPM 应答并处理跨 chunk 拆分
# 2. install() - 安装 stdin 增量解码器与 XTermParser 兼容包装
# 技术栈: Python 3.11+, Textual 8.2.8
# 相关文件: tui/src/noeta_tui/app.py, tui/tests/test_textual_input_compat.py
# 变更日志:
#   v1.0.0-20261219165230 (2026-12-19 16:52:30 UTC+8) 新增最小运行时兼容，忽略非法 UTF-8 字节
#   v1.0.2-20261219234330 (2026-12-19 23:43:30 UTC+8) 过滤 CSI DECRPM 应答并处理跨 chunk 拆分
# ==============================================================================
"""Textual 8.2.8 linux_driver 对 stdin 使用严格 UTF-8 解码：遇到 X10 鼠标上报
（ESC [ M 后跟大于等于 0x80 的坐标字节）会抛出 UnicodeDecodeError。本模块做
最小运行时兼容，不修改 Textual 源码，在保留严格行为之外忽略此类非法字节。
同时过滤终端回送的 CSI DECRPM 应答（ESC [ ? ... $ y），避免进入输入组件。"""

from __future__ import annotations

import codecs
import re
from typing import Any

_C_DECRPM_REPLY = re.compile(r"\x1b\[\?[0-9;]+\$y")
_C_DECRPM_INCOMPLETE_TAIL = re.compile(r"\x1b\[\?[0-9;]*\$?$")


# 函数名称: _install_parser_compat
# 功能: 包装 XTermParser.feed，过滤 CSI DECRPM 应答并处理跨 chunk 拆分
# 参数: 无
# 返回: None
# 调用方: install()
def _install_parser_compat() -> None:
    """包装 XTermParser.feed，过滤 CSI DECRPM 应答并处理跨 chunk 拆分。"""
    try:
        from textual import _xterm_parser
    except Exception:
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
        tail_match = _C_DECRPM_INCOMPLETE_TAIL.search(combined)
        if tail_match is not None:
            self._memexcode_input_pending_tail = tail_match.group(0)
            combined = combined[: tail_match.start()]
        else:
            self._memexcode_input_pending_tail = ""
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
# 调用方: noeta_tui.app 模块加载时
def install() -> None:
    """为 textual.drivers.linux_driver 的 stdin 增量解码器安装兼容包装。"""
    _install_parser_compat()
    try:
        from textual.drivers import linux_driver
    except Exception:
        return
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
# 版本: v1.0.2-20261219234330
# 更新时间: 2026-12-19 23:43:30 UTC+8
# 总函数数: 2
# File Name: textual_input_compat.py
# File Path: /opt/memex-code/tui/src/noeta_tui/textual_input_compat.py
# 项目: noeta-tui
# 基于: 最优解方案 v1 C1 与 Textual 8.2.8 linux_driver
# ------------------------------------------------------------------------------
# 函数清单:
# 1. _install_parser_compat() - 包装 XTermParser.feed，过滤 CSI DECRPM 应答并处理跨 chunk 拆分
# 2. install() - 安装 stdin 增量解码器与 XTermParser 兼容包装
# 技术栈: Python 3.11+, Textual 8.2.8
# 相关文件: tui/src/noeta_tui/app.py, tui/tests/test_textual_input_compat.py
# 变更日志:
#   v1.0.0-20261219165230 (2026-12-19 16:52:30 UTC+8) 新增最小运行时兼容，忽略非法 UTF-8 字节
#   v1.0.2-20261219234330 (2026-12-19 23:43:30 UTC+8) 过滤 CSI DECRPM 应答并处理跨 chunk 拆分
# ==============================================================================
