"""memex's terminal UI: ``memex`` with no arguments opens it (the
entry-point group ``memex_code.frontends``, name ``tui``)."""

from __future__ import annotations

import sys
from typing import Any

from memex_code.host.app import FrontEndStart

__all__ = ["run"]

# 终端恢复序列：关闭鼠标上报、粘贴、窗口缩放带内上报并恢复光标显示。
_RESTORE_SEQUENCES = (
    "\x1b[?1000l\x1b[?1003l\x1b[?1015l\x1b[?1006l"
    "\x1b[?2004l\x1b[?2048l\x1b[?25h"
)


# 函数名称: _restore_terminal
# 功能: 还原终端输入模式并清空输入队列
# 参数: 无
# 返回: None
# 调用方: run() 的 finally 分支
def _restore_terminal() -> None:
    """向 stdout 写入终端恢复序列并 flush，随后尽量清空 stdin 输入队列。

    两步各自吞掉异常，确保不掩盖调用方的原始异常。
    """
    try:
        from memex_code_tui import textual_input_compat
        textual_input_compat.disable_mouse_now()
    except (ImportError, AttributeError):
        pass
    try:
        sys.stdout.write(_RESTORE_SEQUENCES)
        sys.stdout.flush()
    except Exception:  # noqa: BLE001
        pass
    try:
        import termios

        termios.tcflush(sys.stdin.fileno(), termios.TCIFLUSH)
    except Exception:  # noqa: BLE001
        pass
# 函数结束: _restore_terminal


def run(app: Any, start: FrontEndStart) -> None:
    """Run the terminal UI on ``app`` (an ``AppAPI``: ``LocalApp`` or
    ``RemoteApp``) until the person quits; exits with the app's code when it
    is not 0 (``-c`` with nothing to continue). An error that ended it is
    raised again here, after the terminal is restored."""
    from memex_code_tui import textual_input_compat
    from memex_code_tui.app import MemexApp

    warning = textual_input_compat.startup_diagnostics()
    if warning:
        print(warning, file=sys.stderr)

    tui = MemexApp(app, agent=start.agent, model=start.model, cwd=start.cwd,
                   resume=start.resume, permission_mode=start.permission_mode,
                   task_config=start.task_config, on_server=start.on_server, start=start)
    if getattr(sys.stdin, "isatty", lambda: False)():
        textual_input_compat.clear_pending_mouse()
    try:
        tui.run()
    finally:
        _restore_terminal()
    if tui.crashed is not None:
        raise tui.crashed
    if tui.return_code:
        raise SystemExit(tui.return_code)
