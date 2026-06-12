# Test Project - Task Management API

A production-ready REST API for task management built with Flask.

## Features

- **CRUD Operations**: Create, read, update, and delete tasks
- **Filtering & Pagination**: Filter by completion status, priority with paginated results
- **Sorting**: Sort tasks by created date, priority, title, or due date
- **Task Statistics**: Get overview statistics including completion rates
- **API Documentation**: Interactive Swagger UI at `/api/docs`
- **Error Handling**: Proper HTTP status codes and error messages
- **Logging**: Comprehensive logging for key operations

## Tech Stack

- **Framework**: Flask 3.0
- **Database**: SQLAlchemy with SQLite (configurable for PostgreSQL/MySQL)
- **Migrations**: Flask-Migrate
- **API Docs**: Flasgger (Swagger/OpenAPI)
- **Testing**: pytest with pytest-cov

## Project Structure

```
test_project/
├── app/
│   ├── __init__.py          # Package init
│   ├── factory.py           # Application factory
│   ├── api/
│   │   ├── __init__.py
│   │   └── tasks.py         # Tasks API endpoints
│   ├── models/
│   │   ├── __init__.py
│   │   └── task.py          # Task model
│   ├── services/
│   │   ├── __init__.py
│   │   └── task_service.py  # Business logic
│   └── utils/
│       ├── __init__.py
│       ├── config.py        # Configuration
│       └── errors.py        # Error handlers
├── tests/
│   ├── __init__.py
│   ├── conftest.py          # Test fixtures
│   ├── test_models.py       # Model unit tests
│   ├── test_services.py     # Service unit tests
│   └── test_api.py          # API integration tests
├── migrations/              # Database migrations
├── run.py                   # Application entry point
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository** (or create your project directory)

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables** (optional):
   ```bash
   export FLASK_ENV=development
   export SECRET_KEY=your-secret-key-here
   export DATABASE_URL=sqlite:///tasks.db
   ```

## Running the Application

### Development Mode

```bash
# Set environment (optional, defaults to development)
export FLASK_ENV=development

# Run the application
python run.py
```

The API will be available at `http://localhost:5000`

### Production Mode

```bash
# Set required environment variables
export FLASK_ENV=production
export SECRET_KEY=your-production-secret-key

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 "app.factory:create_app()"
```

## API Documentation

Interactive API documentation is available via Swagger UI:

- **Swagger UI**: http://localhost:5000/api/docs
- **OpenAPI JSON**: http://localhost:5000/apispec.json

## API Endpoints

### Health Check
```
GET /health
```

### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/tasks` | Get all tasks (with pagination & filtering) |
| GET | `/api/v1/tasks/{id}` | Get a specific task |
| POST | `/api/v1/tasks` | Create a new task |
| PUT | `/api/v1/tasks/{id}` | Update a task |
| DELETE | `/api/v1/tasks/{id}` | Delete a task |
| POST | `/api/v1/tasks/{id}/complete` | Mark task as completed |
| POST | `/api/v1/tasks/{id}/uncomplete` | Mark task as not completed |
| GET | `/api/v1/tasks/stats` | Get task statistics |

### Query Parameters

- `page` (int): Page number (default: 1)
- `per_page` (int): Items per page (default: 20, max: 100)
- `completed` (boolean): Filter by completion status
- `priority` (int): Filter by priority level (-2 to 2)
- `sort_by` (string): Sort field (created_at, updated_at, priority, due_date, title)
- `order` (string): Sort order (asc, desc)

### Task Fields

```json
{
  "id": 1,
  "title": "Task title (required)",
  "description": "Task description (optional)",
  "completed": false,
  "priority": 0,
  "due_date": "2025-12-31T23:59:59",
  "created_at": "2025-01-01T00:00:00",
  "updated_at": "2025-01-01T00:00:00"
}
```

## Testing

### Run All Tests

```bash
pytest
```

### Run Tests with Coverage

```bash
pytest --cov=app --cov-report=html
```

### Run Specific Test Files

```bash
# Model tests
pytest tests/test_models.py

# Service tests
pytest tests/test_services.py

# API tests
pytest tests/test_api.py
```

### View Coverage Report

```bash
# HTML report
open htmlcov/index.html

# Terminal report
pytest --cov=app --cov-report=term-missing
```

## Configuration

Configuration is managed through environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment (development/production/testing) | development |
| `SECRET_KEY` | Secret key for sessions | Auto-generated |
| `DATABASE_URL` | Database connection string | sqlite:///test_project.db |
| `LOG_LEVEL` | Logging level (DEBUG/INFO/WARNING/ERROR) | INFO |
| `HOST` | Server host | 0.0.0.0 |
| `PORT` | Server port | 5000 |

## Database Migrations

```bash
# Initialize migrations (first time)
flask db init

# Create a migration
flask db migrate -m "Add tasks table"

# Apply migrations
flask db upgrade
```

## Error Handling

The API returns proper HTTP status codes:

| Status Code | Description |
|-------------|-------------|
| 200 | Success |
| 201 | Created |
| 204 | No Content (successful delete) |
| 400 | Bad Request (validation error) |
| 404 | Not Found |
| 405 | Method Not Allowed |
| 500 | Internal Server Error |

Error response format:
```json
{
  "error": "Error message",
  "message": "Detailed message",
  "status_code": 400
}
```

## Logging

Key operations are logged with appropriate levels:

- **INFO**: Successful operations (task created, updated, deleted)
- **WARNING**: Client errors (validation failures, not found)
- **ERROR**: Server errors (database issues)

Logs are output to stdout in the format:
```
2025-01-01 12:00:00 - app.services.task_service - INFO - Task created successfully with ID: 1
```

## Development

### Prerequisites for Development

- Python 3.10+
- PostgreSQL or MySQL (optional, for production-like testing)

### Code Style

The project follows PEP 8 guidelines. Run linting:
```bash
pip install flake8
flake8 app tests
```

## License

MIT License