"""
Flask application factory
"""
import logging
import os
from flask import Flask, jsonify
from flasgger import Swagger

from app.extensions import db, migrate
from app.utils.config import config
from app.utils.errors import register_error_handlers


def create_app(config_name=None):
    """Create and configure the Flask application."""
    app = Flask(__name__)
    
    # Load configuration
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")
    
    app.config.from_object(config[config_name])
    
    # Configure logging
    configure_logging(app)
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    
    # Initialize Swagger for API documentation
    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": "apispec",
                "route": "/apispec.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/api/docs"
    }
    swagger_template = {
        "info": {
            "title": "Test Project API",
            "description": "A production-ready task management REST API",
            "version": "1.0.0"
        }
    }
    Swagger(app, config=swagger_config, template=swagger_template)
    
    # Register error handlers
    register_error_handlers(app)
    
    # Register blueprints
    from app.api.tasks import tasks_bp
    app.register_blueprint(tasks_bp, url_prefix="/api/v1")
    
    # Health check endpoint
    @app.route("/health")
    def health_check():
        return jsonify({"status": "healthy", "version": "1.0.0"})
    
    app.logger.info(f"Application started in {config_name} mode")
    
    return app


def configure_logging(app):
    """Configure application logging."""
    log_level = getattr(logging, app.config.get("LOG_LEVEL", "INFO"))
    
    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    
    # Add handlers to app logger
    app.logger.addHandler(console_handler)
    app.logger.setLevel(log_level)
    
    # Set werkzeug logger to WARNING to reduce noise
    logging.getLogger("werkzeug").setLevel(logging.WARNING)