"""
Test Configuration and Fixtures
"""

import pytest
from datetime import datetime

from app import create_app, db
from app.models.task import Task, TaskStatus, TaskPriority


@pytest.fixture(scope='function')
def app():
    """Create application for testing."""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope='function')
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture(scope='function')
def sample_task(app):
    """Create a sample task for testing."""
    with app.app_context():
        task = Task(
            title='Sample Task',
            description='A sample task for testing',
            status=TaskStatus.PENDING,
            priority=TaskPriority.MEDIUM
        )
        db.session.add(task)
        db.session.commit()
        
        # Refresh to get the ID
        db.session.refresh(task)
        
        task_dict = task.to_dict()
        return task_dict


@pytest.fixture(scope='function')
def multiple_tasks(app):
    """Create multiple tasks for testing."""
    with app.app_context():
        tasks_data = [
            {'title': 'Task 1', 'status': TaskStatus.PENDING, 'priority': TaskPriority.HIGH},
            {'title': 'Task 2', 'status': TaskStatus.IN_PROGRESS, 'priority': TaskPriority.MEDIUM},
            {'title': 'Task 3', 'status': TaskStatus.COMPLETED, 'priority': TaskPriority.LOW},
            {'title': 'Task 4', 'status': TaskStatus.PENDING, 'priority': TaskPriority.URGENT},
        ]
        
        tasks = []
        for data in tasks_data:
            task = Task(
                title=data['title'],
                status=data['status'],
                priority=data['priority']
            )
            db.session.add(task)
            tasks.append(task)
        
        db.session.commit()
        
        return [task.to_dict() for task in tasks]