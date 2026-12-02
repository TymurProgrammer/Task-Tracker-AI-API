from unittest.mock import AsyncMock, MagicMock

from task_tracker_basics.main import app
from task_tracker_basics.services import GeminiClient, get_ai_client

from .configuration_tests import FailingAIClient


async def test_register_and_login(client):
    payload = {"email": "alice@example.com", "username": "alice", "password": "password123"}
    reg = await client.post("/auth/register", json=payload)
    assert reg.status_code == 201

    login = await client.post(
        "/auth/login", data={"username": "alice@example.com", "password": "password123"}
    )
    assert login.status_code == 200
    body = login.json()
    assert "access_token" in body
    assert "refresh_token" in body


async def test_create_and_list_tasks(client, auth_a):
    created = await client.post(
        "/tasks", json={"title": "Write essay", "description": "Global warming"}, headers=auth_a
    )
    assert created.status_code == 201
    assert created.json()["title"] == "Write essay"

    listed = await client.get("/tasks", headers=auth_a)
    assert listed.status_code == 200
    assert len(listed.json()) == 1


async def test_user_cannot_access_foreign_task(client, auth_a, auth_b):
    created = await client.post("/tasks", json={"title": "Private"}, headers=auth_a)
    task_id = created.json()["id"]

    assert (await client.get(f"/tasks/{task_id}", headers=auth_b)).status_code == 404
    assert (
        await client.patch(f"/tasks/{task_id}", json={"is_done": True}, headers=auth_b)
    ).status_code == 404
    assert (await client.delete(f"/tasks/{task_id}", headers=auth_b)).status_code == 404
    assert (
        await client.post(f"/tasks/{task_id}/summarize", headers=auth_b)
    ).status_code == 404

    owner_view = await client.get(f"/tasks/{task_id}", headers=auth_a)
    assert owner_view.status_code == 200
    assert owner_view.json()["is_done"] is False


async def test_patch_null_title_returns_422(client, auth_a):
    created = await client.post("/tasks", json={"title": "Task"}, headers=auth_a)
    task_id = created.json()["id"]

    response = await client.patch(f"/tasks/{task_id}", json={"title": None}, headers=auth_a)
    assert response.status_code == 422


async def test_limit_above_maximum_returns_422(client, auth_a):
    response = await client.get("/tasks?limit=500", headers=auth_a)
    assert response.status_code == 422


async def test_summarize_returns_summary(client, auth_a):
    created = await client.post(
        "/tasks", json={"title": "Write essay", "description": "Global warming"}, headers=auth_a
    )
    task_id = created.json()["id"]

    response = await client.post(f"/tasks/{task_id}/summarize", headers=auth_a)
    assert response.status_code == 200
    assert response.json()["summary"] == "fake summary"


async def test_summarize_returns_502_when_ai_fails(client, auth_a):
    app.dependency_overrides[get_ai_client] = lambda: FailingAIClient()
    created = await client.post("/tasks", json={"title": "Task"}, headers=auth_a)
    task_id = created.json()["id"]

    response = await client.post(f"/tasks/{task_id}/summarize", headers=auth_a)
    assert response.status_code == 502


async def test_gemini_client_builds_config():
    client = GeminiClient(api_key="fake-key", model_name="fake-model")
    client._client = MagicMock()
    client._client.models.generate_content = AsyncMock(return_value=MagicMock(text=" ok "))

    assert await client.summarize("some task") == "ok"