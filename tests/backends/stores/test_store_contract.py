"""The store contract (``memex_code.testing.store_contract``) for each store this
package ships."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from memex_code.backends.stores.sqlite import SqliteStore
from memex_code.core.store import Store
from memex_code.testing.store_contract import *  # noqa: F403


@pytest.fixture(params=["sqlite", "postgres"])
async def store(request: pytest.FixtureRequest, tmp_path: Path) -> AsyncIterator[Store]:
    s: Store
    if request.param == "postgres":
        s = request.getfixturevalue("pg").store()
    else:
        s = SqliteStore(str(tmp_path / "t.db"))
    yield s
    await s.close()
