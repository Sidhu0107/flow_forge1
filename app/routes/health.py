"""
Health Check Routes
"""

import logging
from flask import Blueprint, jsonify

logger = logging.getLogger(__name__)

health_bp = Blueprint('health', __name__)


@health_bp.route('/health', methods=['GET'])
def health_check():
    """
    Health check endpoint.
    
    Returns:
        JSON status object
    """
    logger.debug("Health check called")
    
    return jsonify({
        'status': 'healthy',
        'service': 'task-management-api'
    })


@health_bp.route('/ready', methods=['GET'])
def readiness_check():
    """
    Readiness check endpoint.
    
    Returns:
        JSON status object
    """
    logger.debug("Readiness check called")
    
    # Add additional readiness checks here (e.g., database connection)
    return jsonify({
        'status': 'ready',
        'service': 'task-management-api'
    })


@health_bp.route('/', methods=['GET'])
def root():
    """
    Root endpoint.
    
    Returns:
        JSON welcome message
    """
    return jsonify({
        'message': 'Task Management API',
        'version': '1.0.0',
        'docs': '/api/v1/tasks'
    })