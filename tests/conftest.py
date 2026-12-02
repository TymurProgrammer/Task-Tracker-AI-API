import os

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from task_tracker_basics.database import get_db_session
from task_tracker_basics.main import app
from task_tracker_basics.models import Base
from task_tracker_basics.services import AIServiceError, get_ai_client

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+asyncpg://tasks:tasks@localhost:5434/task_tracker_test",
)


class FakeAIClient:
    async def summarize(self, text: str) -> str:
        return "fake summary"


class FailingAIClient:
    async def summarize(self, text: str) -> str:
        raise AIServiceError("boom")


@pytest.fixture
async def engine():
    engine = create_async_engine(TEST_DATABASE_URL, poolclass=NullPool)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture(autouse=True)
def fake_ai():
    app.dependency_overrides[get_ai_client] = lambda: FakeAIClient()


@pytest.fixture
async def client(engine):
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async def override_get_db_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_db_session] = override_get_db_session
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as c:
        yield c
    app.dependency_overrides.clear()


async def register_and_login(client: AsyncClient, email: str) -> dict[str, str]:
    password = "password123"
    await client.post(
        "/auth/register",
        json={"email": email, "username": email.split("@")[0], "password": password},
    )
    response = await client.post(
        "/auth/login", data={"username": email, "password": password}
    )
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
async def auth_a(client):
    return await register_and_login(client, "alice@example.com")


@pytest.fixture
async def auth_b(client):
    return await register_and_login(client, "bob@example.com")