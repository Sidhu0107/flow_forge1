"""
Unit tests for the TaskService.
"""
import pytest
from datetime import datetime, timezone

from app.extensions import db
from app.models.task import Task
from app.services.task_service import TaskService
from app.utils.errors import NotFoundError, ValidationError


class TestTaskService:
    """Tests for the TaskService."""
    
    def test_get_all_empty(self, app):
        """Test getting all tasks when none exist."""
        result = TaskService.get_all()
        
        assert result["tasks"] == []
        assert result["pagination"]["total_items"] == 0
    
    def test_get_all_with_tasks(self, app, sample_tasks):
        """Test getting all tasks."""
        result = TaskService.get_all()
        
        assert len(result["tasks"]) == 5
        assert result["pagination"]["total_items"] == 5
    
    def test_get_all_pagination(self, app, sample_tasks):
        """Test pagination."""
        result = TaskService.get_all(page=1, per_page=2)
        
        assert len(result["tasks"]) == 2
        assert result["pagination"]["page"] == 1
        assert result["pagination"]["per_page"] == 2
        assert result["pagination"]["total_pages"] == 3
        assert result["pagination"]["has_next"] is True
        assert result["pagination"]["has_prev"] is False
    
    def test_get_all_filter_completed(self, app, sample_tasks):
        """Test filtering by completion status."""
        result = TaskService.get_all(completed=True)
        
        assert len(result["tasks"]) == 2
        assert all(task["completed"] for task in result["tasks"])
    
    def test_get_all_filter_priority(self, app, sample_tasks):
        """Test filtering by priority."""
        result = TaskService.get_all(priority=2)
        
        assert len(result["tasks"]) == 2
        assert all(task["priority"] == 2 for task in result["tasks"])
    
    def test_get_all_sort_by_priority(self, app, sample_tasks):
        """Test sorting by priority."""
        result = TaskService.get_all(sort_by="priority", order="desc")
        
        priorities = [task["priority"] for task in result["tasks"]]
        assert priorities == sorted(priorities, reverse=True)
    
    def test_get_by_id(self, app, sample_task):
        """Test getting a task by ID."""
        task = TaskService.get_by_id(sample_task)
        
        assert task is not None
        assert task.id == sample_task
        assert task.title == "Test Task"
    
    def test_get_by_id_not_found(self, app):
        """Test getting a non-existent task."""
        with pytest.raises(NotFoundError):
            TaskService.get_by_id(99999)
    
    def test_create_task(self, app):
        """Test creating a new task."""
        data = {
            "title": "New Task",
            "description": "Task description",
            "priority": 2
        }
        task = TaskService.create(data)
        
        assert task.id is not None
        assert task.title == "New Task"
        assert task.description == "Task description"
        assert task.priority == 2
    
    def test_create_task_without_title(self, app):
        """Test creating a task without title fails."""
        with pytest.raises(ValidationError):
            TaskService.create({})
    
    def test_create_task_with_empty_title(self, app):
        """Test creating a task with empty title fails."""
        with pytest.raises(ValidationError):
            TaskService.create({"title": ""})
    
    def test_create_task_with_due_date(self, app):
        """Test creating a task with due date."""
        data = {
            "title": "Task with Due Date",
            "due_date": "2025-12-31T23:59:59"
        }
        task = TaskService.create(data)
        
        assert task.due_date is not None
    
    def test_create_task_with_invalid_due_date(self, app):
        """Test creating a task with invalid due date fails."""
        with pytest.raises(ValidationError):
            TaskService.create({
                "title": "Task",
                "due_date": "not-a-date"
            })
    
    def test_update_task(self, app, sample_task):
        """Test updating a task."""
        data = {
            "title": "Updated Title",
            "completed": True
        }
        task = TaskService.update(sample_task, data)
        
        assert task.title == "Updated Title"
        assert task.completed is True
    
    def test_update_task_not_found(self, app):
        """Test updating a non-existent task."""
        with pytest.raises(NotFoundError):
            TaskService.update(99999, {"title": "Test"})
    
    def test_update_task_empty_title(self, app, sample_task):
        """Test updating a task with empty title fails."""
        with pytest.raises(ValidationError):
            TaskService.update(sample_task, {"title": ""})
    
    def test_delete_task(self, app, sample_task):
        """Test deleting a task."""
        TaskService.delete(sample_task)
        
        with pytest.raises(NotFoundError):
            TaskService.get_by_id(sample_task)
    
    def test_delete_task_not_found(self, app):
        """Test deleting a non-existent task."""
        with pytest.raises(NotFoundError):
            TaskService.delete(99999)
    
    def test_complete_task(self, app, sample_task):
        """Test marking a task as completed."""
        task = TaskService.complete(sample_task)
        
        assert task.completed is True
    
    def test_uncomplete_task(self, app, sample_task):
        """Test marking a task as not completed."""
        task = TaskService.uncomplete(sample_task)
        
        assert task.completed is False
    
    def test_get_stats(self, app, sample_tasks):
        """Test getting task statistics."""
        stats = TaskService.get_stats()
        
        assert stats["total"] == 5
        assert stats["completed"] == 2
        assert stats["pending"] == 3
        assert "completion_rate" in stats
        assert "by_priority" in stats
        assert stats["by_priority"]["high"] == 2