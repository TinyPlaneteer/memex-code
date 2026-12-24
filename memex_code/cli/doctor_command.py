# ==============================================================================
# 模块名称: memex doctor 只读诊断命令
# 版本: v1.0.1-20261221085108
# 更新时间: 2026-12-21 08:51:08 UTC+8
# 总函数数: 3
# File Name: doctor_command.py
# File Path: /opt/memex-code/memex/cli/doctor_command.py
# 项目: memex-code
# 基于: Python 3.11+;argparse 子命令模式同 memex/cli/mcp_command.py
# ------------------------------------------------------------------------------
# 函数清单:
# 1. add_parser() - 注册 doctor 子命令
# 2. format_report() - 生成只读诊断行(不输出任何环境变量值)
# 3. run() - 打印诊断行并返回 0
# 技术栈: Python 3.11+
# 相关文件: memex/cli/main.py, tests/cli/test_doctor.py
# 变更日志:
#   v1.0.1-20261221085108 (2026-12-21 08:51:08 UTC+8) 新建 doctor 子命令
# ==============================================================================
"""``memex doctor``: read-only terminal environment diagnostics."""

from __future__ import annotations

import argparse
import os
import platform
import sys
from pathlib import Path
from typing import Any


def add_parser(sub: Any) -> argparse.ArgumentParser:
    """Register the doctor subcommand."""
    p = sub.add_parser("doctor", help="print terminal environment diagnostics")
    p.set_defaults(doctor=True)
    return p


def format_report() -> list[str]:
    """Diagnostic lines; never prints environment variable values."""
    try:
        from memex_code.host.stream_json import memex_version
        version = memex_version()
    except Exception:  # noqa: BLE001
        version = "?"
    lang = os.environ.get("LC_ALL") or os.environ.get("LC_CTYPE") or os.environ.get("LANG") or ""
    if not lang:
        locale = "unset"
    elif "utf-8" in lang.lower() or "utf8" in lang.lower():
        locale = "utf-8-ok"
    else:
        locale = "not-utf-8"
    term = (os.environ.get("TERM") or "").strip().lower()
    if not term:
        term_state = "unset"
    elif term == "dumb":
        term_state = "dumb"
    else:
        term_state = "ok"
    try:
        from memex_code.toolkit.env_compat import env_get
        raw = (env_get("MEMEX_MOUSE_REPORT", "") or "").strip().lower()
    except Exception:  # noqa: BLE001
        raw = ""
    mouse = raw if raw in ("on", "off") else "auto"
    cfg = Path.home() / ".config" / "memex"
    return [
        "memex doctor",
        f"memex: {version}",
        f"python: {platform.python_version()}",
        f"locale: {locale}",
        f"term: {term_state}",
        f"stdout_encoding: {getattr(sys.stdout, 'encoding', '?')}",
        f"mouse_report: {mouse}",
        f"config_dir: {'exists' if cfg.is_dir() else 'missing'}",
    ]


def run(args: Any) -> int:
    """Print the diagnostics and return 0."""
    for line in format_report():
        print(line)
    return 0
