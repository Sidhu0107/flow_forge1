"""
Tasks API endpoints.
"""
import logging
from flask import Blueprint, request, jsonify
from flasgger import swag_from

from app.services.task_service import TaskService
from app.utils.config import config

logger = logging.getLogger(__name__)

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.route("/tasks", methods=["GET"])
def get_tasks():
    """
    Get all tasks with pagination and filtering
    ---
    tags:
      - Tasks
    parameters:
      - name: page
        in: query
        type: integer
        default: 1
        description: Page number
      - name: per_page
        in: query
        type: integer
        default: 20
        description: Items per page
      - name: completed
        in: query
        type: boolean
        description: Filter by completion status
      - name: priority
        in: query
        type: integer
        description: Filter by priority level
      - name: sort_by
        in: query
        type: string
        default: created_at
        enum: [created_at, updated_at, priority, due_date, title]
        description: Field to sort by
      - name: order
        in: query
        type: string
        default: desc
        enum: [asc, desc]
        description: Sort order
    responses:
      200:
        description: List of tasks
        schema:
          type: object
          properties:
            tasks:
              type: array
              items:
                type: object
            pagination:
              type: object
    """
    logger.info("GET /tasks - Fetching tasks")
    
    # Get query parameters
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get(
        "per_page", 
        20, 
        type=int
    )
    completed = request.args.get("completed", type=lambda x: x.lower() == "true")
    priority = request.args.get("priority", type=int)
    sort_by = request.args.get("sort_by", "created_at")
    order = request.args.get("order", "desc")
    
    # Validate pagination
    max_per_page = config["development"].ITEMS_PER_PAGE
    per_page = min(per_page, max_per_page)
    
    result = TaskService.get_all(
        page=page,
        per_page=per_page,
        completed=completed,
        priority=priority,
        sort_by=sort_by,
        order=order
    )
    
    return jsonify(result), 200


@tasks_bp.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    """
    Get a task by ID
    ---
    tags:
      - Tasks
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
    responses:
      200:
        description: Task details
        schema:
          type: object
          properties:
            id:
              type: integer
            title:
              type: string
            description:
              type: string
            completed:
              type: boolean
            priority:
              type: integer
            due_date:
              type: string
              format: date-time
            created_at:
              type: string
              format: date-time
            updated_at:
              type: string
              format: date-time
      404:
        description: Task not found
    """
    logger.info(f"GET /tasks/{task_id} - Fetching task")
    
    task = TaskService.get_by_id(task_id)
    return jsonify(task.to_dict()), 200


@tasks_bp.route("/tasks", methods=["POST"])
def create_task():
    """
    Create a new task
    ---
    tags:
      - Tasks
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          required:
            - title
          properties:
            title:
              type: string
              description: Task title
              example: Complete the project
            description:
              type: string
              description: Task description
            completed:
              type: boolean
              default: false
            priority:
              type: integer
              default: 0
              minimum: -2
              maximum: 2
              description: Priority level (-2 to 2)
            due_date:
              type: string
              format: date-time
              description: Due date in ISO 8601 format
    responses:
      201:
        description: Task created successfully
        schema:
          type: object
          properties:
            id:
              type: integer
            title:
              type: string
      400:
        description: Validation error
    """
    logger.info("POST /tasks - Creating task")
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400
    
    task = TaskService.create(data)
    return jsonify(task.to_dict()), 201


@tasks_bp.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    """
    Update a task
    ---
    tags:
      - Tasks
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
            description:
              type: string
            completed:
              type: boolean
            priority:
              type: integer
            due_date:
              type: string
              format: date-time
    responses:
      200:
        description: Task updated successfully
        schema:
          type: object
      404:
        description: Task not found
      400:
        description: Validation error
    """
    logger.info(f"PUT /tasks/{task_id} - Updating task")
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "Request body is required"}), 400
    
    task = TaskService.update(task_id, data)
    return jsonify(task.to_dict()), 200


@tasks_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    """
    Delete a task
    ---
    tags:
      - Tasks
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
    responses:
      204:
        description: Task deleted successfully
      404:
        description: Task not found
    """
    logger.info(f"DELETE /tasks/{task_id} - Deleting task")
    
    TaskService.delete(task_id)
    return "", 204


@tasks_bp.route("/tasks/<int:task_id>/complete", methods=["POST"])
def complete_task(task_id):
    """
    Mark a task as completed
    ---
    tags:
      - Tasks
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
    responses:
      200:
        description: Task marked as completed
        schema:
          type: object
      404:
        description: Task not found
    """
    logger.info(f"POST /tasks/{task_id}/complete - Completing task")
    
    task = TaskService.complete(task_id)
    return jsonify(task.to_dict()), 200


@tasks_bp.route("/tasks/<int:task_id>/uncomplete", methods=["POST"])
def uncomplete_task(task_id):
    """
    Mark a task as not completed
    ---
    tags:
      - Tasks
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
    responses:
      200:
        description: Task marked as not completed
        schema:
          type: object
      404:
        description: Task not found
    """
    logger.info(f"POST /tasks/{task_id}/uncomplete - Uncompleting task")
    
    task = TaskService.uncomplete(task_id)
    return jsonify(task.to_dict()), 200


@tasks_bp.route("/tasks/stats", methods=["GET"])
def get_stats():
    """
    Get task statistics
    ---
    tags:
      - Tasks
    responses:
      200:
        description: Task statistics
        schema:
          type: object
          properties:
            total:
              type: integer
            completed:
              type: integer
            pending:
              type: integer
            completion_rate:
              type: number
            by_priority:
              type: object
            overdue:
              type: integer
    """
    logger.info("GET /tasks/stats - Fetching statistics")
    
    stats = TaskService.get_stats()
    return jsonify(stats), 200