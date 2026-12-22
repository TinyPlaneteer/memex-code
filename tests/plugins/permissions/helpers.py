"""Shared bits for the permissions tests: fake tools and a runner."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from memex_code.backends.stores.sqlite import SqliteStore
from memex_code.core.agent import Agent
from memex_code.core.client import Client
from memex_code.core.extension import Extension
from memex_code.core.runner import Runtime
from memex_code.core.tool import ToolContext, ToolOutput, text_output
from memex_code.plugins.permissions import Permissions
from memex_code.plugins.plan_mode import PlanMode
from memex_code.testing import ScriptedProvider


class Fake:
    """A tool that records its runs and answers ``ran <name>``."""

    description = "fake"
    input_schema: dict[str, Any] = {"type": "object"}
    read_only = False
    clearable = False

    def __init__(self, name: str) -> None:
        self.name = name
        self.runs: list[dict[str, Any]] = []
        #: ``(approved, allowed_outright)`` of each run.
        self.allowed: list[tuple[bool, bool]] = []

    async def run(self, input: dict[str, Any], ctx: ToolContext) -> ToolOutput:
        self.runs.append(input)
        self.allowed.append((ctx.approved, ctx.allowed_outright))
        return text_output(f"ran {self.name}")


async def _no_sleep(_: float) -> None:
    return None


def runtime(store: SqliteStore, provider: ScriptedProvider, *agents: Agent) -> Runtime:
    return Runtime(store=store, agents={a.name: a for a in agents},
                   provider_for=lambda _m: provider, env_for=lambda _s: None,  # type: ignore[arg-type,return-value]
                   sleep=_no_sleep)


def agent(exts: Sequence[Extension], tools: Sequence[Any] = (), name: str = "a",
          one_shot: bool = False) -> Agent:
    return Agent(name=name, model="m", extensions=tuple(exts), tools=tuple(tools),
                 one_shot=one_shot)


def with_plans(perms: Permissions, **plan_mode: Any) -> list[Extension]:
    """``perms`` and the plan-mode plugin, its plan files where ``perms``
    lets them be written."""
    return [perms, PlanMode(plans_dir=perms.plans_dir, **plan_mode)]


async def events(client: Client, tid: str) -> list[Any]:
    return [r.event for r in await client.events(tid)]
