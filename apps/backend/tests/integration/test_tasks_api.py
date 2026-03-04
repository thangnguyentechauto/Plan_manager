import pytest


@pytest.mark.asyncio
class TestTasksAPI:
    async def test_list_tasks(self, client, auth_headers):
        resp = await client.get(
            "/api/tasks?project_id=test-project",
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "items" in data

    async def test_create_task(self, client, auth_headers):
        resp = await client.post(
            "/api/tasks",
            json={
                "title": "Test Task",
                "project_id": "test-project",
                "priority": "high",
            },
            headers=auth_headers,
        )
        assert resp.status_code in [200, 201]
        data = resp.json()
        # May have some reference errors due to missing project, but structure should be correct
