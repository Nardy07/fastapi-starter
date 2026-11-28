"""Task CRUD tests."""

import pytest
from httpx import AsyncClient


class TestTasks:
    """Test task endpoints."""

    @pytest.mark.asyncio
    async def test_create_task(
        self, client: AsyncClient, auth_headers: dict, sample_task_data: dict
    ):
        """Test creating a task."""
        response = await client.post(
            "/api/v1/tasks",
            json=sample_task_data,
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["title"] == sample_task_data["title"]
        assert data["description"] == sample_task_data["description"]
        assert data["completed"] is False
        assert "id" in data
        assert "created_at" in data

    @pytest.mark.asyncio
    async def test_create_task_unauthorized(self, client: AsyncClient, sample_task_data: dict):
        """Test creating a task without auth."""
        response = await client.post("/api/v1/tasks", json=sample_task_data)
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_create_task_invalid_data(self, client: AsyncClient, auth_headers: dict):
        """Test creating a task with invalid data."""
        response = await client.post(
            "/api/v1/tasks",
            json={"title": ""},  # Empty title
            headers=auth_headers,
        )
        assert response.status_code == 422

    @pytest.mark.asyncio
    async def test_list_tasks(
        self, client: AsyncClient, auth_headers: dict, sample_task_data: dict
    ):
        """Test listing tasks."""
        # Create a few tasks
        await client.post("/api/v1/tasks", json=sample_task_data, headers=auth_headers)
        await client.post(
            "/api/v1/tasks",
            json={"title": "Second Task", "description": "Another task"},
            headers=auth_headers,
        )

        response = await client.get("/api/v1/tasks", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["items"]) == 2
        assert data["page"] == 1
        assert data["page_size"] == 20

    @pytest.mark.asyncio
    async def test_list_tasks_pagination(self, client: AsyncClient, auth_headers: dict):
        """Test task pagination."""
        # Create 5 tasks
        for i in range(5):
            await client.post(
                "/api/v1/tasks",
                json={"title": f"Task {i}", "description": f"Description {i}"},
                headers=auth_headers,
            )

        response = await client.get("/api/v1/tasks?page=1&page_size=2", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 5
        assert len(data["items"]) == 2
        assert data["page"] == 1
        assert data["page_size"] == 2
        assert data["total_pages"] == 3

    @pytest.mark.asyncio
    async def test_list_tasks_filter_completed(self, client: AsyncClient, auth_headers: dict):
        """Test filtering tasks by completion status."""
        # Create tasks
        await client.post(
            "/api/v1/tasks",
            json={"title": "Task 1", "description": "Incomplete"},
            headers=auth_headers,
        )
        task2 = await client.post(
            "/api/v1/tasks",
            json={"title": "Task 2", "description": "Complete"},
            headers=auth_headers,
        )

        # Mark one as completed
        await client.patch(
            f"/api/v1/tasks/{task2.json()['id']}",
            json={"completed": True},
            headers=auth_headers,
        )

        # Filter incomplete
        response = await client.get("/api/v1/tasks?completed=false", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["title"] == "Task 1"

        # Filter complete
        response = await client.get("/api/v1/tasks?completed=true", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        assert data["items"][0]["title"] == "Task 2"

    @pytest.mark.asyncio
    async def test_get_task(self, client: AsyncClient, auth_headers: dict, sample_task_data: dict):
        """Test getting a specific task."""
        create_response = await client.post(
            "/api/v1/tasks", json=sample_task_data, headers=auth_headers
        )
        task_id = create_response.json()["id"]

        response = await client.get(f"/api/v1/tasks/{task_id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == task_id
        assert data["title"] == sample_task_data["title"]

    @pytest.mark.asyncio
    async def test_get_task_not_found(self, client: AsyncClient, auth_headers: dict):
        """Test getting a non-existent task."""
        response = await client.get("/api/v1/tasks/99999", headers=auth_headers)
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_get_task_unauthorized(
        self, client: AsyncClient, auth_headers: dict, sample_task_data: dict
    ):
        """Test getting a task without auth."""
        create_response = await client.post(
            "/api/v1/tasks", json=sample_task_data, headers=auth_headers
        )
        task_id = create_response.json()["id"]

        response = await client.get(f"/api/v1/tasks/{task_id}")
        assert response.status_code == 401

    @pytest.mark.asyncio
    async def test_update_task(
        self, client: AsyncClient, auth_headers: dict, sample_task_data: dict
    ):
        """Test updating a task."""
        create_response = await client.post(
            "/api/v1/tasks", json=sample_task_data, headers=auth_headers
        )
        task_id = create_response.json()["id"]

        response = await client.patch(
            f"/api/v1/tasks/{task_id}",
            json={"title": "Updated Title", "completed": True},
            headers=auth_headers,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["completed"] is True
        assert data["description"] == sample_task_data["description"]

    @pytest.mark.asyncio
    async def test_update_task_not_found(self, client: AsyncClient, auth_headers: dict):
        """Test updating a non-existent task."""
        response = await client.patch(
            "/api/v1/tasks/99999",
            json={"title": "Updated"},
            headers=auth_headers,
        )
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_task(
        self, client: AsyncClient, auth_headers: dict, sample_task_data: dict
    ):
        """Test deleting a task."""
        create_response = await client.post(
            "/api/v1/tasks", json=sample_task_data, headers=auth_headers
        )
        task_id = create_response.json()["id"]

        response = await client.delete(f"/api/v1/tasks/{task_id}", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["detail"] == "Task deleted successfully"

        # Verify it's gone
        get_response = await client.get(f"/api/v1/tasks/{task_id}", headers=auth_headers)
        assert get_response.status_code == 404

    @pytest.mark.asyncio
    async def test_delete_task_not_found(self, client: AsyncClient, auth_headers: dict):
        """Test deleting a non-existent task."""
        response = await client.delete("/api/v1/tasks/99999", headers=auth_headers)
        assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_task_isolation(
        self, client: AsyncClient, auth_headers: dict, db_session, sample_task_data: dict
    ):
        """Test that users can only access their own tasks."""
        from app.core.security import get_password_hash
        from app.models.user import User

        # Create another user
        other_user = User(
            email="other@example.com",
            hashed_password=get_password_hash("password123"),
            full_name="Other User",
        )
        db_session.add(other_user)
        await db_session.flush()

        # Login as other user
        other_login = await client.post(
            "/api/v1/auth/login",
            json={"email": "other@example.com", "password": "password123"},
        )
        other_headers = {"Authorization": f"Bearer {other_login.json()['access_token']}"}

        # Create task as first user
        create_response = await client.post(
            "/api/v1/tasks", json=sample_task_data, headers=auth_headers
        )
        task_id = create_response.json()["id"]

        # Try to access as other user
        response = await client.get(f"/api/v1/tasks/{task_id}", headers=other_headers)
        assert response.status_code == 404  # Not found for other user
