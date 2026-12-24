# ==============================================================================
# 模块名称: memex doctor 只读诊断命令测试
# 版本: v1.0.1-20261221085108
# 更新时间: 2026-12-21 08:51:08 UTC+8
# 总函数数: 2
# File Name: test_doctor.py
# File Path: /opt/memex-code/tests/cli/test_doctor.py
# 项目: memex-code
# 基于: pytest
# ------------------------------------------------------------------------------
# 函数清单:
# 1. test_doctor_report_has_key_lines() - 输出含关键行
# 2. test_doctor_never_prints_secret_value() - 不输出环境变量值
# 技术栈: Python 3.11+, pytest
# 相关文件: memex/cli/doctor_command.py
# 变更日志:
#   v1.0.1-20261221085108 (2026-12-21 08:51:08 UTC+8) 新建
# ==============================================================================

from __future__ import annotations

from memex_code.cli import doctor_command


def test_doctor_report_has_key_lines() -> None:
    lines = doctor_command.format_report()
    assert lines[0] == "memex doctor"
    assert any(line.startswith("memex: ") for line in lines)
    assert any(line.startswith("locale: ") for line in lines)
    assert any(line.startswith("mouse_report: ") for line in lines)


def test_doctor_never_prints_secret_value(monkeypatch) -> None:
    monkeypatch.setenv("MEMEX_API_KEY", "SECRET-VALUE-123456")
    lines = doctor_command.format_report()
    assert all("SECRET-VALUE-123456" not in line for line in lines)
