"""
Custom error handlers for the application.
"""
from flask import jsonify
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError


class APIError(Exception):
    """Base API error class."""
    
    def __init__(self, message, status_code=400, payload=None):
        super().__init__()
        self.message = message
        self.status_code = status_code
        self.payload = payload or {}
    
    def to_dict(self):
        error_dict = dict(self.payload)
        error_dict["error"] = self.message
        error_dict["status_code"] = self.status_code
        return error_dict


class NotFoundError(APIError):
    """Resource not found error."""
    
    def __init__(self, message="Resource not found", payload=None):
        super().__init__(message, status_code=404, payload=payload)


class ValidationError(APIError):
    """Validation error."""
    
    def __init__(self, message="Validation failed", payload=None):
        super().__init__(message, status_code=400, payload=payload)


class ConflictError(APIError):
    """Conflict error for duplicate resources."""
    
    def __init__(self, message="Resource already exists", payload=None):
        super().__init__(message, status_code=409, payload=payload)


def register_error_handlers(app):
    """Register error handlers with the Flask app."""
    
    @app.errorhandler(APIError)
    def handle_api_error(error):
        """Handle custom API errors."""
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        app.logger.warning(f"API Error: {error.message} (status: {error.status_code})")
        return response
    
    @app.errorhandler(400)
    def handle_bad_request(error):
        """Handle bad request errors."""
        app.logger.warning(f"Bad Request: {str(error)}")
        return jsonify({
            "error": "Bad Request",
            "message": str(error.description) if hasattr(error, "description") else str(error),
            "status_code": 400
        }), 400
    
    @app.errorhandler(404)
    def handle_not_found(error):
        """Handle not found errors."""
        app.logger.warning(f"Not Found: {str(error)}")
        return jsonify({
            "error": "Not Found",
            "message": "The requested resource was not found",
            "status_code": 404
        }), 404
    
    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        """Handle method not allowed errors."""
        app.logger.warning(f"Method Not Allowed: {str(error)}")
        return jsonify({
            "error": "Method Not Allowed",
            "message": "The method is not allowed for this resource",
            "status_code": 405
        }), 405
    
    @app.errorhandler(500)
    def handle_internal_error(error):
        """Handle internal server errors."""
        app.logger.error(f"Internal Server Error: {str(error)}")
        return jsonify({
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "status_code": 500
        }), 500
    
    @app.errorhandler(SQLAlchemyError)
    def handle_database_error(error):
        """Handle database errors."""
        app.logger.error(f"Database Error: {str(error)}")
        return jsonify({
            "error": "Database Error",
            "message": "A database error occurred",
            "status_code": 500
        }), 500
    
    @app.errorhandler(HTTPException)
    def handle_http_exception(error):
        """Handle all HTTP exceptions."""
        app.logger.warning(f"HTTP Exception: {error.code} - {error.description}")
        return jsonify({
            "error": error.name,
            "message": error.description,
            "status_code": error.code
        }), error.code