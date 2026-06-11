# Task Management API

A production-ready REST API for managing tasks, built with Flask and SQLAlchemy.

## Features

- **CRUD Operations**: Create, read, update, and delete tasks
- **Task Status Management**: Track tasks through pending, in-progress, completed, and cancelled states
- **Priority Levels**: Organize tasks by low, medium, high, and urgent priorities
- **Due Dates**: Set and track deadlines for tasks
- **Filtering & Pagination**: Filter tasks by status/priority with pagination support
- **Statistics**: Get aggregated task statistics
- **Health Checks**: Built-in health and readiness endpoints
- **Comprehensive Testing**: Unit and integration tests with high coverage

## Tech Stack

- **Framework**: Flask 3.0
- **Database**: SQLAlchemy with SQLite (easily swappable to PostgreSQL/MySQL)
- **Testing**: pytest with pytest-flask and pytest-cov
- **Production Server**: Gunicorn

## Project Structure

```
├── app/
│   ├── __init__.py         # Application factory
│   ├── models/
│   │   └── task.py         # Task model
│   ├── routes/
│   │   ├── health.py       # Health check endpoints
│   │   └── tasks.py        # Task CRUD endpoints
│   ├── services/
│   │   └── task_service.py # Business logic layer
│   └── utils/
│       └── errors.py       # Custom error classes
├── tests/
│   ├── conftest.py         # Test fixtures
│   ├── unit/               # Unit tests
│   └── integration/        # Integration tests
├── config.py               # Configuration management
├── run.py                  # Application entry point
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository** (or extract the project files)

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env with your settings (SECRET_KEY is required in production)
   ```

## Running the Application

### Development Mode

```bash
python run.py
```

The API will be available at `http://localhost:5000`

### Production Mode

```bash
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

### Using Flask CLI

```bash
export FLASK_APP=run.py
export FLASK_ENV=development
flask run
```

## Running Tests

### Run All Tests

```bash
pytest
```

### Run Tests with Coverage Report

```bash
pytest --cov=app --cov-report=html --cov-report=term-missing
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest tests/unit/

# Integration tests only
pytest tests/integration/

# Run with verbose output
pytest -v
```

## API Documentation

### Base URL

```
http://localhost:5000/api/v1
```

### Endpoints

#### Health Checks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/ready` | Readiness check |

#### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/tasks` | List all tasks |
| GET | `/tasks/<id>` | Get a single task |
| POST | `/tasks` | Create a new task |
| PUT | `/tasks/<id>` | Update a task |
| DELETE | `/tasks/<id>` | Delete a task |
| POST | `/tasks/<id>/complete` | Mark task as completed |
| POST | `/tasks/<id>/cancel` | Mark task as cancelled |
| GET | `/tasks/stats` | Get task statistics |

### Request Examples

#### Create a Task

```bash
curl -X POST http://localhost:5000/api/v1/tasks \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Complete project documentation",
    "description": "Write comprehensive API documentation",
    "priority": "high",
    "due_date": "2025-12-31T23:59:59"
  }'
```

#### Get All Tasks (with filtering)

```bash
# Get pending tasks
curl "http://localhost:5000/api/v1/tasks?status=pending"

# Get high priority tasks
curl "http://localhost:5000/api/v1/tasks?priority=high"

# Pagination
curl "http://localhost:5000/api/v1/tasks?limit=10&offset=0"
```

#### Update a Task

```bash
curl -X PUT http://localhost:5000/api/v1/tasks/1 \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Updated title",
    "status": "in_progress"
  }'
```

#### Delete a Task

```bash
curl -X DELETE http://localhost:5000/api/v1/tasks/1
```

### Response Format

#### Success Response

```json
{
  "data": { ... },
  "message": "Operation successful"
}
```

#### Error Response

```json
{
  "error": "Error Type",
  "message": "Detailed error message"
}
```

### HTTP Status Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request (validation error) |
| 404 | Not Found |
| 405 | Method Not Allowed |
| 500 | Internal Server Error |

## Task Properties

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Unique identifier (auto-generated) |
| `title` | string | Task title (required, max 255 chars) |
| `description` | string | Task description (optional) |
| `status` | string | One of: `pending`, `in_progress`, `completed`, `cancelled` |
| `priority` | string | One of: `low`, `medium`, `high`, `urgent` |
| `due_date` | datetime | Task deadline (ISO 8601 format, optional) |
| `created_at` | datetime | Creation timestamp (auto-generated) |
| `updated_at` | datetime | Last update timestamp (auto-generated) |
| `completed_at` | datetime | Completion timestamp (auto-set when completed) |

## Configuration

Environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `development` | Environment: development/testing/production |
| `SECRET_KEY` | (random) | Secret key for sessions (required in production) |
| `DATABASE_URL` | `sqlite:///tasks.db` | Database connection string |
| `LOG_LEVEL` | `INFO` | Logging level |
| `HOST` | `0.0.0.0` | Server host |
| `PORT` | `5000` | Server port |
| `CORS_ORIGINS` | `*` | CORS allowed origins |

## Database

The application uses SQLAlchemy ORM. By default, it uses SQLite for simplicity. To use PostgreSQL:

```bash
export DATABASE_URL=postgresql://user:password@localhost:5432/tasks
```

Database migrations are handled by Flask-Migrate:

```bash
# Initialize migrations
flask db init

# Create a migration
flask db migrate -m "Add tasks table"

# Apply migrations
flask db upgrade
```

## License

MIT License