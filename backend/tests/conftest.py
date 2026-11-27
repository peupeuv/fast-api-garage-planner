from collections.abc import Awaitable, Callable
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from garage_planner import models  # noqa: F401
from garage_planner.core.config import settings
from garage_planner.db.base import Base
from garage_planner.db.session import get_session
from garage_planner.main import app


@pytest.fixture
async def client():
    engine = create_async_engine(settings.test_database_url, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    test_session = async_sessionmaker(engine, expire_on_commit=False)

    async def override_get_session():
        async with test_session() as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    app.dependency_overrides.clear()
    await engine.dispose()


@pytest.fixture
async def make_garage(client: AsyncClient) -> Callable[[str, str], Awaitable[dict[str, Any]]]:
    async def _make_garage(name: str, city: str) -> dict[str, Any]:
        resp = await client.post("/garages", json={"name": name, "city": city})
        assert resp.status_code == 201
        data: dict[str, Any] = resp.json()
        return data

    return _make_garage
