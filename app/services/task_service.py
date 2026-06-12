"""
Task service for business logic operations.
"""
import logging
from datetime import datetime
from typing import Optional, List, Dict, Any

from app.extensions import db
from app.models.task import Task
from app.utils.errors import NotFoundError, ValidationError

logger = logging.getLogger(__name__)


class TaskService:
    """Service class for task-related operations."""
    
    @staticmethod
    def get_all(
        page: int = 1,
        per_page: int = 20,
        completed: Optional[bool] = None,
        priority: Optional[int] = None,
        sort_by: str = "created_at",
        order: str = "desc"
    ) -> Dict[str, Any]:
        """
        Get all tasks with pagination and filtering.
        
        Args:
            page: Page number (1-indexed)
            per_page: Number of items per page
            completed: Filter by completion status
            priority: Filter by priority level
            sort_by: Field to sort by
            order: Sort order (asc/desc)
        
        Returns:
            Dictionary with tasks and pagination info
        """
        logger.info(f"Fetching tasks - page: {page}, per_page: {per_page}")
        
        query = Task.query
        
        # Apply filters
        if completed is not None:
            query = query.filter(Task.completed == completed)
        
        if priority is not None:
            query = query.filter(Task.priority == priority)
        
        # Apply sorting
        sort_column = getattr(Task, sort_by, Task.created_at)
        if order == "desc":
            query = query.order_by(sort_column.desc())
        else:
            query = query.order_by(sort_column.asc())
        
        # Paginate
        pagination = query.paginate(page=page, per_page=per_page, error_out=False)
        
        logger.info(f"Found {pagination.total} tasks matching criteria")
        
        return {
            "tasks": [task.to_dict() for task in pagination.items],
            "pagination": {
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total_pages": pagination.pages,
                "total_items": pagination.total,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev
            }
        }
    
    @staticmethod
    def get_by_id(task_id: int) -> Task:
        """
        Get a task by ID.
        
        Args:
            task_id: The task ID
        
        Returns:
            Task instance
        
        Raises:
            NotFoundError: If task not found
        """
        logger.info(f"Fetching task with ID: {task_id}")
        
        task = Task.query.get(task_id)
        if not task:
            logger.warning(f"Task not found: {task_id}")
            raise NotFoundError(f"Task with ID {task_id} not found")
        
        return task
    
    @staticmethod
    def create(data: Dict[str, Any]) -> Task:
        """
        Create a new task.
        
        Args:
            data: Task data dictionary
        
        Returns:
            Created Task instance
        
        Raises:
            ValidationError: If validation fails
        """
        logger.info(f"Creating new task: {data.get('title', 'Untitled')}")
        
        # Validate required fields
        if not data.get("title"):
            logger.warning("Task creation failed: missing title")
            raise ValidationError("Title is required")
        
        if data.get("title") and len(data["title"]) > 255:
            logger.warning("Task creation failed: title too long")
            raise ValidationError("Title must be 255 characters or less")
        
        # Parse due_date if provided
        due_date = None
        if data.get("due_date"):
            try:
                due_date = datetime.fromisoformat(data["due_date"].replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                logger.warning(f"Invalid due_date format: {data['due_date']}")
                raise ValidationError("Invalid due_date format. Use ISO 8601 format.")
        
        # Create task
        task = Task(
            title=data["title"],
            description=data.get("description"),
            completed=data.get("completed", False),
            priority=data.get("priority", 0),
            due_date=due_date
        )
        
        db.session.add(task)
        db.session.commit()
        
        logger.info(f"Task created successfully with ID: {task.id}")
        return task
    
    @staticmethod
    def update(task_id: int, data: Dict[str, Any]) -> Task:
        """
        Update an existing task.
        
        Args:
            task_id: The task ID
            data: Updated task data
        
        Returns:
            Updated Task instance
        
        Raises:
            NotFoundError: If task not found
            ValidationError: If validation fails
        """
        logger.info(f"Updating task ID: {task_id}")
        
        task = TaskService.get_by_id(task_id)
        
        # Validate title if provided
        if "title" in data:
            if not data["title"]:
                logger.warning(f"Task update failed for {task_id}: empty title")
                raise ValidationError("Title cannot be empty")
            if len(data["title"]) > 255:
                logger.warning(f"Task update failed for {task_id}: title too long")
                raise ValidationError("Title must be 255 characters or less")
        
        # Parse due_date if provided
        if "due_date" in data:
            if data["due_date"]:
                try:
                    data["due_date"] = datetime.fromisoformat(
                        data["due_date"].replace("Z", "+00:00")
                    )
                except (ValueError, AttributeError):
                    logger.warning(f"Invalid due_date format: {data['due_date']}")
                    raise ValidationError("Invalid due_date format. Use ISO 8601 format.")
        
        # Update task
        task.update_from_dict(data)
        db.session.commit()
        
        logger.info(f"Task updated successfully: {task_id}")
        return task
    
    @staticmethod
    def delete(task_id: int) -> None:
        """
        Delete a task.
        
        Args:
            task_id: The task ID
        
        Raises:
            NotFoundError: If task not found
        """
        logger.info(f"Deleting task ID: {task_id}")
        
        task = TaskService.get_by_id(task_id)
        db.session.delete(task)
        db.session.commit()
        
        logger.info(f"Task deleted successfully: {task_id}")
    
    @staticmethod
    def complete(task_id: int) -> Task:
        """
        Mark a task as completed.
        
        Args:
            task_id: The task ID
        
        Returns:
            Updated Task instance
        
        Raises:
            NotFoundError: If task not found
        """
        logger.info(f"Marking task as completed: {task_id}")
        
        task = TaskService.get_by_id(task_id)
        task.completed = True
        task.updated_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f"Task marked as completed: {task_id}")
        return task
    
    @staticmethod
    def uncomplete(task_id: int) -> Task:
        """
        Mark a task as not completed.
        
        Args:
            task_id: The task ID
        
        Returns:
            Updated Task instance
        
        Raises:
            NotFoundError: If task not found
        """
        logger.info(f"Marking task as not completed: {task_id}")
        
        task = TaskService.get_by_id(task_id)
        task.completed = False
        task.updated_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f"Task marked as not completed: {task_id}")
        return task
    
    @staticmethod
    def get_stats() -> Dict[str, Any]:
        """
        Get task statistics.
        
        Returns:
            Dictionary with task statistics
        """
        logger.info("Fetching task statistics")
        
        total = Task.query.count()
        completed = Task.query.filter(Task.completed == True).count()
        pending = total - completed
        
        # Priority breakdown
        high_priority = Task.query.filter(Task.priority >= 2).count()
        medium_priority = Task.query.filter(Task.priority == 1).count()
        low_priority = Task.query.filter(Task.priority <= 0).count()
        
        # Overdue tasks
        now = datetime.utcnow()
        overdue = Task.query.filter(
            Task.due_date < now,
            Task.completed == False
        ).count()
        
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "completion_rate": round(completed / total * 100, 2) if total > 0 else 0,
            "by_priority": {
                "high": high_priority,
                "medium": medium_priority,
                "low": low_priority
            },
            "overdue": overdue
        }