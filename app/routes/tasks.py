"""
Task Routes - API Endpoints
"""

import logging
from datetime import datetime
from flask import Blueprint, request, jsonify

from app.services.task_service import TaskService
from app.utils.errors import APIError, ValidationError

logger = logging.getLogger(__name__)

tasks_bp = Blueprint('tasks', __name__)


@tasks_bp.route('', methods=['GET'])
def list_tasks():
    """
    List all tasks with optional filtering.
    
    Query Parameters:
        status: Filter by task status
        priority: Filter by task priority
        limit: Maximum number of results (default: 100)
        offset: Number of results to skip (default: 0)
    
    Returns:
        JSON array of tasks
    """
    logger.info("Listing tasks")
    
    try:
        status = request.args.get('status')
        priority = request.args.get('priority')
        limit = request.args.get('limit', 100, type=int)
        offset = request.args.get('offset', 0, type=int)
        
        tasks = TaskService.get_all_tasks(
            status=status,
            priority=priority,
            limit=limit,
            offset=offset
        )
        
        return jsonify({
            'data': [task.to_dict() for task in tasks],
            'meta': {
                'total': len(tasks),
                'limit': limit,
                'offset': offset
            }
        })
    except ValueError as e:
        raise ValidationError(str(e))


@tasks_bp.route('/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """
    Get a single task by ID.
    
    Args:
        task_id: Task ID
    
    Returns:
        JSON task object
    """
    logger.info(f"Getting task: {task_id}")
    
    task = TaskService.get_task(task_id)
    if not task:
        raise APIError('Task not found', status_code=404)
    
    return jsonify({'data': task.to_dict()})


@tasks_bp.route('', methods=['POST'])
def create_task():
    """
    Create a new task.
    
    Request Body:
        title: Task title (required)
        description: Task description (optional)
        priority: Task priority (optional, default: medium)
        due_date: ISO format due date (optional)
    
    Returns:
        JSON task object
    """
    logger.info("Creating new task")
    
    data = request.get_json()
    
    if not data:
        raise ValidationError('Request body is required')
    
    title = data.get('title')
    if not title:
        raise ValidationError('Title is required')
    
    description = data.get('description')
    priority = data.get('priority', 'medium')
    due_date = None
    
    if 'due_date' in data and data['due_date']:
        try:
            due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
        except ValueError:
            raise ValidationError('Invalid due_date format. Use ISO format.')
    
    try:
        task = TaskService.create_task(
            title=title,
            description=description,
            priority=priority,
            due_date=due_date
        )
        
        return jsonify({
            'data': task.to_dict(),
            'message': 'Task created successfully'
        }), 201
    except ValueError as e:
        raise ValidationError(str(e))


@tasks_bp.route('/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    """
    Update an existing task.
    
    Args:
        task_id: Task ID
    
    Request Body:
        title: Task title (optional)
        description: Task description (optional)
        status: Task status (optional)
        priority: Task priority (optional)
        due_date: ISO format due date (optional)
    
    Returns:
        JSON task object
    """
    logger.info(f"Updating task: {task_id}")
    
    data = request.get_json()
    
    if not data:
        raise ValidationError('Request body is required')
    
    due_date = None
    if 'due_date' in data and data['due_date']:
        try:
            due_date = datetime.fromisoformat(data['due_date'].replace('Z', '+00:00'))
        except ValueError:
            raise ValidationError('Invalid due_date format. Use ISO format.')
    
    try:
        task = TaskService.update_task(
            task_id=task_id,
            title=data.get('title'),
            description=data.get('description'),
            status=data.get('status'),
            priority=data.get('priority'),
            due_date=due_date
        )
        
        if not task:
            raise APIError('Task not found', status_code=404)
        
        return jsonify({
            'data': task.to_dict(),
            'message': 'Task updated successfully'
        })
    except ValueError as e:
        raise ValidationError(str(e))


@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    """
    Delete a task.
    
    Args:
        task_id: Task ID
    
    Returns:
        Success message
    """
    logger.info(f"Deleting task: {task_id}")
    
    deleted = TaskService.delete_task(task_id)
    if not deleted:
        raise APIError('Task not found', status_code=404)
    
    return jsonify({
        'message': 'Task deleted successfully'
    })


@tasks_bp.route('/<int:task_id>/complete', methods=['POST'])
def complete_task(task_id):
    """
    Mark a task as completed.
    
    Args:
        task_id: Task ID
    
    Returns:
        JSON task object
    """
    logger.info(f"Marking task as complete: {task_id}")
    
    task = TaskService.mark_complete(task_id)
    if not task:
        raise APIError('Task not found', status_code=404)
    
    return jsonify({
        'data': task.to_dict(),
        'message': 'Task marked as completed'
    })


@tasks_bp.route('/<int:task_id>/cancel', methods=['POST'])
def cancel_task(task_id):
    """
    Mark a task as cancelled.
    
    Args:
        task_id: Task ID
    
    Returns:
        JSON task object
    """
    logger.info(f"Marking task as cancelled: {task_id}")
    
    task = TaskService.mark_cancelled(task_id)
    if not task:
        raise APIError('Task not found', status_code=404)
    
    return jsonify({
        'data': task.to_dict(),
        'message': 'Task marked as cancelled'
    })


@tasks_bp.route('/stats', methods=['GET'])
def get_stats():
    """
    Get task statistics.
    
    Returns:
        JSON statistics object
    """
    logger.info("Getting task statistics")
    
    stats = TaskService.get_task_stats()
    return jsonify({'data': stats})