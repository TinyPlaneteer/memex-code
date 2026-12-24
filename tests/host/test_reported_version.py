"""Where memex names its own version to the other side (an ACP editor, an
MCP server, an OpenAPI reader), it names the installed package's."""

from __future__ import annotations

from importlib.metadata import version
from pathlib import Path

import pytest

from memex_code.backends.stores.sqlite import SqliteStore
from memex_code.core.agent import Agent
from memex_code.host.local import LocalApp
from memex_code.testing import ScriptedProvider

INSTALLED = version("memex-code")


async def test_acp_reports_the_installed_version(tmp_path: Path) -> None:
    pytest.importorskip("acp")
    from memex_code.host.acp import MemexAcpAgent

    app = LocalApp(SqliteStore(str(tmp_path / "t.db")), [Agent(name="main", model="m")],
                   ScriptedProvider([]), env_for=lambda _s: None)
    reply = await MemexAcpAgent(app).initialize(protocol_version=1)
    await app.stop()
    assert reply.agent_info is not None and reply.agent_info.version == INSTALLED


def test_mcp_client_info_names_the_installed_version() -> None:
    from memex_code.plugins.mcp.client import initialize_params

    assert initialize_params()["clientInfo"]["version"] == INSTALLED


def test_openapi_document_names_the_installed_version() -> None:
    pytest.importorskip("starlette")
    from memex_code.host._http_openapi import OPENAPI

    assert OPENAPI["info"]["version"] == INSTALLED
