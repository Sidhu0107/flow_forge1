"""
Test configuration and fixtures.
"""
import pytest
from datetime import datetime

from app.factory import create_app
from app.extensions import db
from app.models.task import Task


@pytest.fixture(scope="function")
def app():
    """Create application for the tests."""
    app = create_app("testing")
    
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture(scope="function")
def client(app):
    """Create a test client for the tests."""
    with app.test_client() as test_client:
        yield test_client


@pytest.fixture
def sample_task(app):
    """Create a sample task for testing."""
    task = Task(
        title="Test Task",
        description="This is a test task",
        completed=False,
        priority=1,
        due_date=datetime(2025, 12, 31, 23, 59, 59)
    )
    db.session.add(task)
    db.session.commit()
    
    task_id = task.id
    yield task_id


@pytest.fixture
def sample_tasks(app):
    """Create multiple sample tasks for testing."""
    tasks = [
        Task(title="Task 1", completed=False, priority=2),
        Task(title="Task 2", completed=True, priority=1),
        Task(title="Task 3", completed=False, priority=0),
        Task(title="Task 4", completed=True, priority=2),
        Task(title="Task 5", completed=False, priority=1),
    ]
    for task in tasks:
        db.session.add(task)
    db.session.commit()
    
    yield [task.id for task in tasks]