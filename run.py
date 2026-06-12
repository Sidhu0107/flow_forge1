#!/usr/bin/env python
"""
Entry point for running the Flask application.
"""
import os
from app.factory import create_app

# Get the configuration from environment
config_name = os.environ.get("FLASK_ENV", "development")

# Create the application instance
app = create_app(config_name)

if __name__ == "__main__":
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    
    app.run(host=host, port=port, debug=debug)