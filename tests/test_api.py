"""
Integration tests for the Tasks API endpoints.
"""
import json
import pytest


class TestHealthEndpoint:
    """Tests for the health check endpoint."""
    
    def test_health_check(self, client):
        """Test health check returns healthy status."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["status"] == "healthy"
        assert "version" in data


class TestTasksAPI:
    """Tests for the Tasks API endpoints."""
    
    def test_get_tasks_empty(self, client):
        """Test getting tasks when none exist."""
        response = client.get("/api/v1/tasks")
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["tasks"] == []
        assert data["pagination"]["total_items"] == 0
    
    def test_create_task(self, client):
        """Test creating a new task."""
        response = client.post(
            "/api/v1/tasks",
            data=json.dumps({
                "title": "New Task",
                "description": "Task description",
                "priority": 2
            }),
            content_type="application/json"
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data["title"] == "New Task"
        assert data["description"] == "Task description"
        assert data["priority"] == 2
        assert data["completed"] is False
        assert "id" in data
    
    def test_create_task_without_title(self, client):
        """Test creating a task without title fails."""
        response = client.post(
            "/api/v1/tasks",
            data=json.dumps({}),
            content_type="application/json"
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert "error" in data
    
    def test_create_task_empty_body(self, client):
        """Test creating a task with empty body fails."""
        response = client.post(
            "/api/v1/tasks",
            content_type="application/json"
        )
        
        assert response.status_code == 400
    
    def test_get_task(self, client):
        """Test getting a specific task."""
        # Create a task first
        create_response = client.post(
            "/api/v1/tasks",
            data=json.dumps({"title": "Test Task"}),
            content_type="application/json"
        )
        task_id = json.loads(create_response.data)["id"]
        
        # Get the task
        response = client.get(f"/api/v1/tasks/{task_id}")
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["id"] == task_id
        assert data["title"] == "Test Task"
    
    def test_get_task_not_found(self, client):
        """Test getting a non-existent task."""
        response = client.get("/api/v1/tasks/99999")
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert "error" in data
    
    def test_update_task(self, client):
        """Test updating a task."""
        # Create a task first
        create_response = client.post(
            "/api/v1/tasks",
            data=json.dumps({"title": "Original Title"}),
            content_type="application/json"
        )
        task_id = json.loads(create_response.data)["id"]
        
        # Update the task
        response = client.put(
            f"/api/v1/tasks/{task_id}",
            data=json.dumps({
                "title": "Updated Title",
                "completed": True
            }),
            content_type="application/json"
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["title"] == "Updated Title"
        assert data["completed"] is True
    
    def test_update_task_not_found(self, client):
        """Test updating a non-existent task."""
        response = client.put(
            "/api/v1/tasks/99999",
            data=json.dumps({"title": "Updated"}),
            content_type="application/json"
        )
        
        assert response.status_code == 404
    
    def test_delete_task(self, client):
        """Test deleting a task."""
        # Create a task first
        create_response = client.post(
            "/api/v1/tasks",
            data=json.dumps({"title": "To Delete"}),
            content_type="application/json"
        )
        task_id = json.loads(create_response.data)["id"]
        
        # Delete the task
        response = client.delete(f"/api/v1/tasks/{task_id}")
        
        assert response.status_code == 204
        
        # Verify task is deleted
        get_response = client.get(f"/api/v1/tasks/{task_id}")
        assert get_response.status_code == 404
    
    def test_delete_task_not_found(self, client):
        """Test deleting a non-existent task."""
        response = client.delete("/api/v1/tasks/99999")
        
        assert response.status_code == 404
    
    def test_complete_task(self, client):
        """Test marking a task as completed."""
        # Create a task first
        create_response = client.post(
            "/api/v1/tasks",
            data=json.dumps({"title": "To Complete", "completed": False}),
            content_type="application/json"
        )
        task_id = json.loads(create_response.data)["id"]
        
        # Complete the task
        response = client.post(f"/api/v1/tasks/{task_id}/complete")
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["completed"] is True
    
    def test_uncomplete_task(self, client):
        """Test marking a task as not completed."""
        # Create a completed task first
        create_response = client.post(
            "/api/v1/tasks",
            data=json.dumps({"title": "To Uncomplete", "completed": True}),
            content_type="application/json"
        )
        task_id = json.loads(create_response.data)["id"]
        
        # Uncomplete the task
        response = client.post(f"/api/v1/tasks/{task_id}/uncomplete")
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["completed"] is False
    
    def test_get_stats(self, client):
        """Test getting task statistics."""
        # Create some tasks
        for i in range(3):
            client.post(
                "/api/v1/tasks",
                data=json.dumps({
                    "title": f"Task {i}",
                    "completed": i % 2 == 0
                }),
                content_type="application/json"
            )
        
        response = client.get("/api/v1/tasks/stats")
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data["total"] == 3
        assert data["completed"] == 2  # Tasks 0 and 2
        assert data["pending"] == 1
        assert "completion_rate" in data
        assert "by_priority" in data
    
    def test_get_tasks_with_pagination(self, client):
        """Test getting tasks with pagination."""
        # Create 5 tasks
        for i in range(5):
            client.post(
                "/api/v1/tasks",
                data=json.dumps({"title": f"Task {i}"}),
                content_type="application/json"
            )
        
        # Get first page with 2 items
        response = client.get("/api/v1/tasks?page=1&per_page=2")
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data["tasks"]) == 2
        assert data["pagination"]["page"] == 1
        assert data["pagination"]["per_page"] == 2
        assert data["pagination"]["total_items"] == 5
    
    def test_get_tasks_filter_completed(self, client):
        """Test filtering tasks by completion status."""
        # Create tasks
        client.post(
            "/api/v1/tasks",
            data=json.dumps({"title": "Completed", "completed": True}),
            content_type="application/json"
        )
        client.post(
            "/api/v1/tasks",
            data=json.dumps({"title": "Pending", "completed": False}),
            content_type="application/json"
        )
        
        # Filter by completed
        response = client.get("/api/v1/tasks?completed=true")
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data["tasks"]) == 1
        assert data["tasks"][0]["title"] == "Completed"
    
    def test_get_tasks_sort(self, client):
        """Test sorting tasks."""
        # Create tasks with different priorities
        for priority in [0, 2, 1]:
            client.post(
                "/api/v1/tasks",
                data=json.dumps({
                    "title": f"Priority {priority}",
                    "priority": priority
                }),
                content_type="application/json"
            )
        
        # Sort by priority descending
        response = client.get("/api/v1/tasks?sort_by=priority&order=desc")
        
        assert response.status_code == 200
        data = json.loads(response.data)
        priorities = [task["priority"] for task in data["tasks"]]
        assert priorities == [2, 1, 0]


class TestErrorHandling:
    """Tests for error handling."""
    
    def test_method_not_allowed(self, client):
        """Test method not allowed response."""
        response = client.patch("/api/v1/tasks")
        
        assert response.status_code == 405
        data = json.loads(response.data)
        assert "error" in data
    
    def test_invalid_json(self, client):
        """Test handling of invalid JSON."""
        response = client.post(
            "/api/v1/tasks",
            data="not valid json",
            content_type="application/json"
        )
        
        assert response.status_code == 400