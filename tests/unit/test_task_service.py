"""
Unit Tests for Task Service
"""

import pytest
from datetime import datetime

from app import db
from app.models.task import Task, TaskStatus, TaskPriority
from app.services.task_service import TaskService


class TestTaskServiceCreate:
    """Test cases for TaskService.create_task."""
    
    def test_create_task_basic(self, app):
        """Test creating a basic task."""
        with app.app_context():
            task = TaskService.create_task(title='New Task')
            
            assert task.id is not None
            assert task.title == 'New Task'
            assert task.status == TaskStatus.PENDING
            assert task.priority == TaskPriority.MEDIUM
    
    def test_create_task_with_all_fields(self, app):
        """Test creating a task with all fields."""
        with app.app_context():
            due = datetime(2025, 12, 31)
            task = TaskService.create_task(
                title='Full Task',
                description='Task description',
                priority=TaskPriority.HIGH,
                due_date=due
            )
            
            assert task.description == 'Task description'
            assert task.priority == TaskPriority.HIGH
            assert task.due_date == due
    
    def test_create_task_invalid_priority(self, app):
        """Test creating a task with invalid priority."""
        with app.app_context():
            with pytest.raises(ValueError) as excinfo:
                TaskService.create_task(title='Task', priority='invalid')
            
            assert 'Invalid priority' in str(excinfo.value)


class TestTaskServiceGet:
    """Test cases for TaskService.get_task."""
    
    def test_get_existing_task(self, app):
        """Test getting an existing task."""
        with app.app_context():
            task = Task(title='Test Task')
            db.session.add(task)
            db.session.commit()
            
            retrieved = TaskService.get_task(task.id)
            
            assert retrieved is not None
            assert retrieved.title == 'Test Task'
    
    def test_get_non_existing_task(self, app):
        """Test getting a non-existing task."""
        with app.app_context():
            retrieved = TaskService.get_task(9999)
            assert retrieved is None


class TestTaskServiceGetAll:
    """Test cases for TaskService.get_all_tasks."""
    
    def test_get_all_tasks_empty(self, app):
        """Test getting all tasks when database is empty."""
        with app.app_context():
            tasks = TaskService.get_all_tasks()
            assert len(tasks) == 0
    
    def test_get_all_tasks_with_data(self, app):
        """Test getting all tasks with existing data."""
        with app.app_context():
            for i in range(5):
                db.session.add(Task(title=f'Task {i}'))
            db.session.commit()
            
            tasks = TaskService.get_all_tasks()
            assert len(tasks) == 5
    
    def test_get_all_tasks_filter_by_status(self, app):
        """Test filtering tasks by status."""
        with app.app_context():
            db.session.add(Task(title='Pending', status=TaskStatus.PENDING))
            db.session.add(Task(title='Completed', status=TaskStatus.COMPLETED))
            db.session.commit()
            
            pending = TaskService.get_all_tasks(status=TaskStatus.PENDING)
            completed = TaskService.get_all_tasks(status=TaskStatus.COMPLETED)
            
            assert len(pending) == 1
            assert pending[0].title == 'Pending'
            assert len(completed) == 1
            assert completed[0].title == 'Completed'
    
    def test_get_all_tasks_filter_by_priority(self, app):
        """Test filtering tasks by priority."""
        with app.app_context():
            db.session.add(Task(title='High', priority=TaskPriority.HIGH))
            db.session.add(Task(title='Low', priority=TaskPriority.LOW))
            db.session.commit()
            
            high = TaskService.get_all_tasks(priority=TaskPriority.HIGH)
            
            assert len(high) == 1
            assert high[0].priority == TaskPriority.HIGH
    
    def test_get_all_tasks_pagination(self, app):
        """Test task pagination."""
        with app.app_context():
            for i in range(10):
                db.session.add(Task(title=f'Task {i}'))
            db.session.commit()
            
            page1 = TaskService.get_all_tasks(limit=3, offset=0)
            page2 = TaskService.get_all_tasks(limit=3, offset=3)
            
            assert len(page1) == 3
            assert len(page2) == 3


class TestTaskServiceUpdate:
    """Test cases for TaskService.update_task."""
    
    def test_update_task_title(self, app):
        """Test updating task title."""
        with app.app_context():
            task = Task(title='Original')
            db.session.add(task)
            db.session.commit()
            
            updated = TaskService.update_task(task.id, title='Updated')
            
            assert updated.title == 'Updated'
    
    def test_update_task_status_to_completed(self, app):
        """Test updating task status to completed."""
        with app.app_context():
            task = Task(title='Task')
            db.session.add(task)
            db.session.commit()
            
            updated = TaskService.update_task(task.id, status=TaskStatus.COMPLETED)
            
            assert updated.status == TaskStatus.COMPLETED
            assert updated.completed_at is not None
    
    def test_update_task_status_from_completed(self, app):
        """Test updating task status from completed to something else."""
        with app.app_context():
            task = Task(title='Task', status=TaskStatus.COMPLETED)
            db.session.add(task)
            db.session.commit()
            
            updated = TaskService.update_task(task.id, status=TaskStatus.PENDING)
            
            assert updated.status == TaskStatus.PENDING
            assert updated.completed_at is None
    
    def test_update_non_existing_task(self, app):
        """Test updating a non-existing task."""
        with app.app_context():
            result = TaskService.update_task(9999, title='New')
            assert result is None
    
    def test_update_task_invalid_status(self, app):
        """Test updating task with invalid status."""
        with app.app_context():
            task = Task(title='Task')
            db.session.add(task)
            db.session.commit()
            
            with pytest.raises(ValueError) as excinfo:
                TaskService.update_task(task.id, status='invalid')
            
            assert 'Invalid status' in str(excinfo.value)


class TestTaskServiceDelete:
    """Test cases for TaskService.delete_task."""
    
    def test_delete_existing_task(self, app):
        """Test deleting an existing task."""
        with app.app_context():
            task = Task(title='Task')
            db.session.add(task)
            db.session.commit()
            task_id = task.id
            
            result = TaskService.delete_task(task_id)
            
            assert result is True
            assert Task.query.get(task_id) is None
    
    def test_delete_non_existing_task(self, app):
        """Test deleting a non-existing task."""
        with app.app_context():
            result = TaskService.delete_task(9999)
            assert result is False


class TestTaskServiceStats:
    """Test cases for TaskService.get_task_stats."""
    
    def test_get_stats_empty_database(self, app):
        """Test getting stats from empty database."""
        with app.app_context():
            stats = TaskService.get_task_stats()
            
            assert stats['total'] == 0
            assert stats['by_status']['pending'] == 0
            assert stats['by_priority']['medium'] == 0
    
    def test_get_stats_with_data(self, app):
        """Test getting stats with existing data."""
        with app.app_context():
            db.session.add(Task(title='T1', status=TaskStatus.PENDING, priority=TaskPriority.HIGH))
            db.session.add(Task(title='T2', status=TaskStatus.COMPLETED, priority=TaskPriority.LOW))
            db.session.add(Task(title='T3', status=TaskStatus.PENDING, priority=TaskPriority.HIGH))
            db.session.commit()
            
            stats = TaskService.get_task_stats()
            
            assert stats['total'] == 3
            assert stats['by_status']['pending'] == 2
            assert stats['by_status']['completed'] == 1
            assert stats['by_priority']['high'] == 2
            assert stats['by_priority']['low'] == 1


class TestTaskServiceMarkComplete:
    """Test cases for TaskService.mark_complete."""
    
    def test_mark_complete(self, app):
        """Test marking a task as complete."""
        with app.app_context():
            task = Task(title='Task')
            db.session.add(task)
            db.session.commit()
            
            completed = TaskService.mark_complete(task.id)
            
            assert completed.status == TaskStatus.COMPLETED
            assert completed.completed_at is not None


class TestTaskServiceMarkCancelled:
    """Test cases for TaskService.mark_cancelled."""
    
    def test_mark_cancelled(self, app):
        """Test marking a task as cancelled."""
        with app.app_context():
            task = Task(title='Task')
            db.session.add(task)
            db.session.commit()
            
            cancelled = TaskService.mark_cancelled(task.id)
            
            assert cancelled.status == TaskStatus.CANCELLED