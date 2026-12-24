"""Memex: durable AI agents.

The names a host or a plugin author needs, importable from ``memex``
(loaded on first use, so ``import memex`` stays cheap). Everything else is
imported from its module: ``memex_code.core.*`` (the kernel), ``memex_code.toolkit.*``,
``memex_code.plugins.*``, ``memex_code.backends.*``, ``memex_code.host.*``, ``memex_code.agents``.
``memex_code.cli`` is the ``memex`` command and its terminal UI, not SDK.
"""

from __future__ import annotations

from importlib import import_module
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from memex_code.agents import default_agents
    from memex_code.agents.agent_files import parse_agent_file, read_agent_dir
    from memex_code.core.agent import Agent
    from memex_code.core.client import Client
    from memex_code.core.events import Recorded
    from memex_code.core.extension import (
        Allow,
        Ask,
        Command,
        CommandContext,
        ContextPart,
        Deny,
        Extension,
        Notice,
        Reminder,
        Rewrite,
        StatusItem,
        TaskView,
        ToolChanges,
        UiItem,
        UnknownUiCall,
        Widget,
    )
    from memex_code.core.loop.state import TaskState
    from memex_code.core.questions import ask, read_answer
    from memex_code.core.registry import provider, store
    from memex_code.core.runner import Runtime
    from memex_code.core.tool import Tool, ToolContext, ToolOutput, text_output
    from memex_code.core.types import ToolUse
    from memex_code.host.local import LocalApp
    from memex_code.host.remote import RemoteClient
    from memex_code.toolkit.function_tool import function_tool

#: Public name -> the module that defines it.
_EXPORTS = {
    "Agent": "memex_code.core.agent",
    "Allow": "memex_code.core.extension",
    "Ask": "memex_code.core.extension",
    "Client": "memex_code.core.client",
    "Command": "memex_code.core.extension",
    "CommandContext": "memex_code.core.extension",
    "ContextPart": "memex_code.core.extension",
    "Deny": "memex_code.core.extension",
    "Extension": "memex_code.core.extension",
    "LocalApp": "memex_code.host.local",
    "Notice": "memex_code.core.extension",
    "Recorded": "memex_code.core.events",
    "Reminder": "memex_code.core.extension",
    "RemoteClient": "memex_code.host.remote",
    "Rewrite": "memex_code.core.extension",
    "Runtime": "memex_code.core.runner",
    "StatusItem": "memex_code.core.extension",
    "TaskState": "memex_code.core.loop.state",
    "TaskView": "memex_code.core.extension",
    "Tool": "memex_code.core.tool",
    "ToolChanges": "memex_code.core.extension",
    "ToolContext": "memex_code.core.tool",
    "ToolOutput": "memex_code.core.tool",
    "ToolUse": "memex_code.core.types",
    "UiItem": "memex_code.core.extension",
    "UnknownUiCall": "memex_code.core.extension",
    "Widget": "memex_code.core.extension",
    "ask": "memex_code.core.questions",
    "default_agents": "memex_code.agents",
    "function_tool": "memex_code.toolkit.function_tool",
    "parse_agent_file": "memex_code.agents.agent_files",
    "provider": "memex_code.core.registry",
    "read_agent_dir": "memex_code.agents.agent_files",
    "read_answer": "memex_code.core.questions",
    "store": "memex_code.core.registry",
    "text_output": "memex_code.core.tool",
}

__all__ = [
    "Agent",
    "Allow",
    "Ask",
    "Client",
    "Command",
    "CommandContext",
    "ContextPart",
    "Deny",
    "Extension",
    "LocalApp",
    "Notice",
    "Recorded",
    "Reminder",
    "RemoteClient",
    "Rewrite",
    "Runtime",
    "StatusItem",
    "TaskState",
    "TaskView",
    "Tool",
    "ToolChanges",
    "ToolContext",
    "ToolOutput",
    "ToolUse",
    "UiItem",
    "UnknownUiCall",
    "Widget",
    "ask",
    "connect",
    "default_agents",
    "function_tool",
    "parse_agent_file",
    "provider",
    "read_agent_dir",
    "read_answer",
    "store",
    "text_output",
]


def __getattr__(name: str) -> Any:
    module = _EXPORTS.get(name)
    if module is None:
        raise AttributeError(f"module 'memex' has no attribute {name!r}")
    value = getattr(import_module(module), name)
    globals()[name] = value
    return value


def connect(url: str, *, token: str | None = None, **kw: Any) -> Client | RemoteClient:
    """A client for the tasks at ``url``:

    * ``sqlite:///path`` or ``postgres://…`` — a ``Client`` on that store
      (in this process; run workers with ``memex_code.Runtime``);
    * ``http://…`` / ``https://…`` — a ``RemoteClient`` for a ``memex serve``
      server (``token`` is its bearer token).

    Extra keywords go to the client's constructor."""
    if url.startswith(("http://", "https://")):
        from memex_code.host.remote import RemoteClient

        return RemoteClient(url, token=token, **kw)
    from memex_code.core.client import Client
    from memex_code.core.registry import store

    return Client(store(url), **kw)
