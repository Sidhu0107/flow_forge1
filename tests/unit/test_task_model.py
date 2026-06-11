"""
Unit Tests for Task Model
"""

import pytest
from datetime import datetime

from app import db
from app.models.task import Task, TaskStatus, TaskPriority


class TestTaskModel:
    """Test cases for Task model."""
    
    def test_task_creation(self, app):
        """Test creating a new task."""
        with app.app_context():
            task = Task(
                title='Test Task',
                description='Test description',
                status=TaskStatus.PENDING,
                priority=TaskPriority.HIGH
            )
            db.session.add(task)
            db.session.commit()
            
            assert task.id is not None
            assert task.title == 'Test Task'
            assert task.description == 'Test description'
            assert task.status == TaskStatus.PENDING
            assert task.priority == TaskPriority.HIGH
            assert task.created_at is not None
            assert task.updated_at is not None
    
    def test_task_to_dict(self, app):
        """Test task serialization to dictionary."""
        with app.app_context():
            task = Task(
                title='Test Task',
                description='Test description',
                status=TaskStatus.PENDING,
                priority=TaskPriority.MEDIUM
            )
            db.session.add(task)
            db.session.commit()
            
            task_dict = task.to_dict()
            
            assert task_dict['id'] == task.id
            assert task_dict['title'] == 'Test Task'
            assert task_dict['description'] == 'Test description'
            assert task_dict['status'] == 'pending'
            assert task_dict['priority'] == 'medium'
            assert 'created_at' in task_dict
            assert 'updated_at' in task_dict
    
    def test_task_to_brief_dict(self, app):
        """Test task brief serialization."""
        with app.app_context():
            task = Task(
                title='Test Task',
                status=TaskStatus.PENDING,
                priority=TaskPriority.HIGH
            )
            db.session.add(task)
            db.session.commit()
            
            brief_dict = task.to_brief_dict()
            
            assert 'id' in brief_dict
            assert 'title' in brief_dict
            assert 'status' in brief_dict
            assert 'priority' in brief_dict
            assert 'description' not in brief_dict
    
    def test_task_with_due_date(self, app):
        """Test task with due date."""
        with app.app_context():
            due = datetime(2025, 12, 31, 23, 59, 59)
            task = Task(
                title='Task with due date',
                due_date=due
            )
            db.session.add(task)
            db.session.commit()
            
            task_dict = task.to_dict()
            
            assert task_dict['due_date'] is not None
            assert '2025-12-31' in task_dict['due_date']
    
    def test_task_repr(self, app):
        """Test task string representation."""
        with app.app_context():
            task = Task(title='Test Task')
            db.session.add(task)
            db.session.commit()
            
            result = repr(task)
            assert 'Task' in result
            assert str(task.id) in result
            assert 'Test Task' in result


class TestTaskStatus:
    """Test cases for TaskStatus constants."""
    
    def test_status_choices(self):
        """Test all status choices are valid."""
        expected = ['pending', 'in_progress', 'completed', 'cancelled']
        assert TaskStatus.CHOICES == expected
    
    def test_validate_status_valid(self):
        """Test validating valid status."""
        assert Task.validate_status('pending') is True
        assert Task.validate_status('completed') is True
    
    def test_validate_status_invalid(self):
        """Test validating invalid status."""
        assert Task.validate_status('invalid') is False
        assert Task.validate_status('') is False


class TestTaskPriority:
    """Test cases for TaskPriority constants."""
    
    def test_priority_choices(self):
        """Test all priority choices are valid."""
        expected = ['low', 'medium', 'high', 'urgent']
        assert TaskPriority.CHOICES == expected
    
    def test_validate_priority_valid(self):
        """Test validating valid priority."""
        assert Task.validate_priority('low') is True
        assert Task.validate_priority('urgent') is True
    
    def test_validate_priority_invalid(self):
        """Test validating invalid priority."""
        assert Task.validate_priority('invalid') is False
        assert Task.validate_priority('critical') is False