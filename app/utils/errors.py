"""
Custom Error Classes
"""

from flask import jsonify


class APIError(Exception):
    """Base API error class."""
    
    def __init__(self, message, status_code=500):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
    
    def to_dict(self):
        return {
            'error': 'API Error',
            'message': self.message
        }


class ValidationError(APIError):
    """Validation error for request data."""
    
    def __init__(self, message):
        super().__init__(message, status_code=400)
    
    def to_dict(self):
        return {
            'error': 'Validation Error',
            'message': self.message
        }


class NotFoundError(APIError):
    """Resource not found error."""
    
    def __init__(self, resource='Resource'):
        super().__init__(f'{resource} not found', status_code=404)
    
    def to_dict(self):
        return {
            'error': 'Not Found',
            'message': self.message
        }


class ConflictError(APIError):
    """Resource conflict error."""
    
    def __init__(self, message):
        super().__init__(message, status_code=409)
    
    def to_dict(self):
        return {
            'error': 'Conflict',
            'message': self.message
        }