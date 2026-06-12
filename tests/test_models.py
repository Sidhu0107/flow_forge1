"""
Unit tests for the Task model.
"""
import pytest
from datetime import datetime, timezone

from app.extensions import db
from app.models.task import Task


class TestTaskModel:
    """Tests for the Task model."""
    
    def test_create_task(self, app):
        """Test creating a new task."""
        task = Task(
            title="Test Task",
            description="Test description",
            completed=False,
            priority=1
        )
        db.session.add(task)
        db.session.commit()
        
        assert task.id is not None
        assert task.title == "Test Task"
        assert task.description == "Test description"
        assert task.completed is False
        assert task.priority == 1
        assert task.created_at is not None
        assert task.updated_at is not None
    
    def test_task_to_dict(self, app):
        """Test converting task to dictionary."""
        task = Task(
            title="Test Task",
            description="Test description",
            completed=True,
            priority=2,
            due_date=datetime(2025, 6, 15, 12, 0, 0, tzinfo=timezone.utc)
        )
        db.session.add(task)
        db.session.commit()
        
        task_dict = task.to_dict()
        
        assert task_dict["id"] == task.id
        assert task_dict["title"] == "Test Task"
        assert task_dict["description"] == "Test description"
        assert task_dict["completed"] is True
        assert task_dict["priority"] == 2
        assert "2025-06-15" in task_dict["due_date"]
    
    def test_task_to_brief_dict(self, app):
        """Test converting task to brief dictionary."""
        task = Task(
            title="Test Task",
            description="Full description here",
            completed=False,
            priority=1
        )
        db.session.add(task)
        db.session.commit()
        
        brief_dict = task.to_brief_dict()
        
        assert "id" in brief_dict
        assert "title" in brief_dict
        assert "completed" in brief_dict
        assert "priority" in brief_dict
        assert "description" not in brief_dict
        assert "created_at" not in brief_dict
    
    def test_task_from_dict(self, app):
        """Test creating task from dictionary."""
        data = {
            "title": "From Dict Task",
            "description": "Created from dict",
            "completed": True,
            "priority": 2
        }
        task = Task.from_dict(data)
        db.session.add(task)
        db.session.commit()
        
        assert task.title == "From Dict Task"
        assert task.description == "Created from dict"
        assert task.completed is True
        assert task.priority == 2
    
    def test_task_update_from_dict(self, app):
        """Test updating task from dictionary."""
        task = Task(title="Original Title")
        db.session.add(task)
        db.session.commit()
        original_updated = task.updated_at
        
        data = {
            "title": "Updated Title",
            "description": "New description",
            "completed": True,
            "priority": 2
        }
        task.update_from_dict(data)
        db.session.commit()
        
        assert task.title == "Updated Title"
        assert task.description == "New description"
        assert task.completed is True
        assert task.priority == 2
        assert task.updated_at > original_updated
    
    def test_task_repr(self, app):
        """Test task string representation."""
        task = Task(title="Test Task Title That Is Long")
        db.session.add(task)
        db.session.commit()
        
        repr_str = repr(task)
        assert "Task" in repr_str
        assert str(task.id) in repr_str
    
    def test_task_default_values(self, app):
        """Test task default values."""
        task = Task(title="Minimal Task")
        db.session.add(task)
        db.session.commit()
        
        assert task.description is None
        assert task.completed is False
        assert task.priority == 0
        assert task.due_date is None
    
    def test_task_with_due_date(self, app):
        """Test task with due date."""
        due = datetime(2025, 12, 25, 10, 30, 0, tzinfo=timezone.utc)
        task = Task(title="Task with Due", due_date=due)
        db.session.add(task)
        db.session.commit()
        
        task_dict = task.to_dict()
        assert task_dict["due_date"] is not None
        assert "2025-12-25" in task_dict["due_date"]