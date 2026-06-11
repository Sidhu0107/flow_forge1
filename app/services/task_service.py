"""
Task Service - Business Logic Layer
"""

import logging
from datetime import datetime
from typing import Optional, List, Dict, Any

from app import db
from app.models.task import Task, TaskStatus, TaskPriority

logger = logging.getLogger(__name__)


class TaskService:
    """Service class for task-related business logic."""
    
    @staticmethod
    def create_task(
        title: str,
        description: Optional[str] = None,
        priority: str = TaskPriority.MEDIUM,
        due_date: Optional[datetime] = None
    ) -> Task:
        """
        Create a new task.
        
        Args:
            title: Task title (required)
            description: Task description (optional)
            priority: Task priority (default: medium)
            due_date: Task due date (optional)
        
        Returns:
            Created Task instance
        """
        logger.info(f"Creating new task: {title}")
        
        if not Task.validate_priority(priority):
            raise ValueError(f"Invalid priority: {priority}. Must be one of {TaskPriority.CHOICES}")
        
        task = Task(
            title=title,
            description=description,
            priority=priority,
            due_date=due_date,
            status=TaskStatus.PENDING
        )
        
        db.session.add(task)
        db.session.commit()
        
        logger.info(f"Task created with id: {task.id}")
        return task
    
    @staticmethod
    def get_task(task_id: int) -> Optional[Task]:
        """
        Get a task by ID.
        
        Args:
            task_id: Task ID
        
        Returns:
            Task instance or None if not found
        """
        logger.debug(f"Fetching task with id: {task_id}")
        return Task.query.get(task_id)
    
    @staticmethod
    def get_all_tasks(
        status: Optional[str] = None,
        priority: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Task]:
        """
        Get all tasks with optional filtering.
        
        Args:
            status: Filter by status
            priority: Filter by priority
            limit: Maximum number of results
            offset: Number of results to skip
        
        Returns:
            List of Task instances
        """
        logger.debug(f"Fetching tasks with filters - status: {status}, priority: {priority}")
        
        query = Task.query
        
        if status:
            if not Task.validate_status(status):
                raise ValueError(f"Invalid status: {status}. Must be one of {TaskStatus.CHOICES}")
            query = query.filter(Task.status == status)
        
        if priority:
            if not Task.validate_priority(priority):
                raise ValueError(f"Invalid priority: {priority}. Must be one of {TaskPriority.CHOICES}")
            query = query.filter(Task.priority == priority)
        
        tasks = query.order_by(Task.created_at.desc()).limit(limit).offset(offset).all()
        
        logger.debug(f"Found {len(tasks)} tasks")
        return tasks
    
    @staticmethod
    def update_task(
        task_id: int,
        title: Optional[str] = None,
        description: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        due_date: Optional[datetime] = None
    ) -> Optional[Task]:
        """
        Update an existing task.
        
        Args:
            task_id: Task ID
            title: New title (optional)
            description: New description (optional)
            status: New status (optional)
            priority: New priority (optional)
            due_date: New due date (optional)
        
        Returns:
            Updated Task instance or None if not found
        """
        logger.info(f"Updating task with id: {task_id}")
        
        task = Task.query.get(task_id)
        if not task:
            logger.warning(f"Task not found for update: {task_id}")
            return None
        
        if status is not None:
            if not Task.validate_status(status):
                raise ValueError(f"Invalid status: {status}. Must be one of {TaskStatus.CHOICES}")
            task.status = status
            
            # Set completed_at when task is marked as completed
            if status == TaskStatus.COMPLETED and task.completed_at is None:
                task.completed_at = datetime.utcnow()
            elif status != TaskStatus.COMPLETED:
                task.completed_at = None
        
        if priority is not None:
            if not Task.validate_priority(priority):
                raise ValueError(f"Invalid priority: {priority}. Must be one of {TaskPriority.CHOICES}")
            task.priority = priority
        
        if title is not None:
            task.title = title
        
        if description is not None:
            task.description = description
        
        if due_date is not None:
            task.due_date = due_date
        
        db.session.commit()
        
        logger.info(f"Task updated: {task_id}")
        return task
    
    @staticmethod
    def delete_task(task_id: int) -> bool:
        """
        Delete a task.
        
        Args:
            task_id: Task ID
        
        Returns:
            True if deleted, False if not found
        """
        logger.info(f"Deleting task with id: {task_id}")
        
        task = Task.query.get(task_id)
        if not task:
            logger.warning(f"Task not found for deletion: {task_id}")
            return False
        
        db.session.delete(task)
        db.session.commit()
        
        logger.info(f"Task deleted: {task_id}")
        return True
    
    @staticmethod
    def get_task_stats() -> Dict[str, Any]:
        """
        Get task statistics.
        
        Returns:
            Dictionary with task counts by status and priority
        """
        logger.debug("Calculating task statistics")
        
        total = Task.query.count()
        by_status = {}
        by_priority = {}
        
        for status in TaskStatus.CHOICES:
            count = Task.query.filter(Task.status == status).count()
            by_status[status] = count
        
        for priority in TaskPriority.CHOICES:
            count = Task.query.filter(Task.priority == priority).count()
            by_priority[priority] = count
        
        return {
            'total': total,
            'by_status': by_status,
            'by_priority': by_priority
        }
    
    @staticmethod
    def mark_complete(task_id: int) -> Optional[Task]:
        """
        Mark a task as completed.
        
        Args:
            task_id: Task ID
        
        Returns:
            Updated Task instance or None if not found
        """
        logger.info(f"Marking task as complete: {task_id}")
        return TaskService.update_task(task_id, status=TaskStatus.COMPLETED)
    
    @staticmethod
    def mark_cancelled(task_id: int) -> Optional[Task]:
        """
        Mark a task as cancelled.
        
        Args:
            task_id: Task ID
        
        Returns:
            Updated Task instance or None if not found
        """
        logger.info(f"Marking task as cancelled: {task_id}")
        return TaskService.update_task(task_id, status=TaskStatus.CANCELLED)