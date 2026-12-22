"""``memex_code.connect``: one entry point for a store URL or a server URL."""

from __future__ import annotations

from pathlib import Path

import pytest

import memex_code
from memex_code.core.client import Client
from memex_code.host.remote import RemoteClient


async def test_connect_sqlite_url(tmp_path: Path) -> None:
    client = memex_code.connect(f"sqlite:///{tmp_path / 'tasks.db'}")
    assert isinstance(client, Client)
    tid = await client.create("main", "hi")
    assert (await client.get(tid)).status == "ready"
    await client.store.close()


async def test_connect_http_url() -> None:
    client = memex_code.connect("http://127.0.0.1:1", token="t")
    assert isinstance(client, RemoteClient)
    assert client.http.headers["authorization"] == "Bearer t"
    await client.close()


def test_connect_unknown_scheme() -> None:
    with pytest.raises(ValueError):
        memex_code.connect("ftp://x")


def test_top_level_names_load_lazily() -> None:
    import subprocess
    import sys

    import memex_code

    assert set(memex_code.__all__) == {"connect", *memex_code._EXPORTS}
    for name in memex_code._EXPORTS:
        assert getattr(memex_code, name) is not None
    code = "import sys, memex_code; print('memex_code.core.runner' in sys.modules)"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "False"
