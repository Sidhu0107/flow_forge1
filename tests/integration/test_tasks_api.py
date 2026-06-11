"""
Integration Tests for Task API Endpoints
"""

import pytest
import json


class TestTaskCreate:
    """Test cases for POST /api/v1/tasks endpoint."""
    
    def test_create_task_success(self, client):
        """Test creating a task successfully."""
        response = client.post(
            '/api/v1/tasks',
            data=json.dumps({'title': 'New Task'}),
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['data']['title'] == 'New Task'
        assert data['data']['status'] == 'pending'
        assert data['data']['priority'] == 'medium'
        assert 'message' in data
    
    def test_create_task_with_all_fields(self, client):
        """Test creating a task with all fields."""
        response = client.post(
            '/api/v1/tasks',
            data=json.dumps({
                'title': 'Full Task',
                'description': 'Task description',
                'priority': 'high',
                'due_date': '2025-12-31T23:59:59'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['data']['title'] == 'Full Task'
        assert data['data']['description'] == 'Task description'
        assert data['data']['priority'] == 'high'
    
    def test_create_task_missing_title(self, client):
        """Test creating a task without title."""
        response = client.post(
            '/api/v1/tasks',
            data=json.dumps({'description': 'No title'}),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Title is required' in data['message']
    
    def test_create_task_empty_body(self, client):
        """Test creating a task with empty body."""
        response = client.post(
            '/api/v1/tasks',
            data='',
            content_type='application/json'
        )
        
        assert response.status_code == 400
    
    def test_create_task_invalid_priority(self, client):
        """Test creating a task with invalid priority."""
        response = client.post(
            '/api/v1/tasks',
            data=json.dumps({
                'title': 'Task',
                'priority': 'invalid'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Invalid priority' in data['message']
    
    def test_create_task_invalid_due_date(self, client):
        """Test creating a task with invalid due date."""
        response = client.post(
            '/api/v1/tasks',
            data=json.dumps({
                'title': 'Task',
                'due_date': 'invalid-date'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Invalid due_date format' in data['message']


class TestTaskList:
    """Test cases for GET /api/v1/tasks endpoint."""
    
    def test_list_tasks_empty(self, client):
        """Test listing tasks when database is empty."""
        response = client.get('/api/v1/tasks')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['data'] == []
        assert data['meta']['total'] == 0
    
    def test_list_tasks_with_data(self, client, multiple_tasks):
        """Test listing tasks with existing data."""
        response = client.get('/api/v1/tasks')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['data']) == 4
        assert data['meta']['total'] == 4
    
    def test_list_tasks_filter_by_status(self, client, multiple_tasks):
        """Test filtering tasks by status."""
        response = client.get('/api/v1/tasks?status=pending')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['data']) == 2
        for task in data['data']:
            assert task['status'] == 'pending'
    
    def test_list_tasks_filter_by_priority(self, client, multiple_tasks):
        """Test filtering tasks by priority."""
        response = client.get('/api/v1/tasks?priority=high')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['data']) == 1
        assert data['data'][0]['priority'] == 'high'
    
    def test_list_tasks_pagination(self, client, multiple_tasks):
        """Test task pagination."""
        response = client.get('/api/v1/tasks?limit=2&offset=0')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['data']) == 2
        assert data['meta']['limit'] == 2
        assert data['meta']['offset'] == 0
    
    def test_list_tasks_invalid_status(self, client):
        """Test listing tasks with invalid status filter."""
        response = client.get('/api/v1/tasks?status=invalid')
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Invalid status' in data['message']


class TestTaskGet:
    """Test cases for GET /api/v1/tasks/<id> endpoint."""
    
    def test_get_task_success(self, client, sample_task):
        """Test getting a task successfully."""
        task_id = sample_task['id']
        response = client.get(f'/api/v1/tasks/{task_id}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['id'] == task_id
        assert data['data']['title'] == 'Sample Task'
    
    def test_get_task_not_found(self, client):
        """Test getting a non-existing task."""
        response = client.get('/api/v1/tasks/9999')
        
        assert response.status_code == 404
        data = response.get_json()
        assert 'not found' in data['message'].lower()


class TestTaskUpdate:
    """Test cases for PUT /api/v1/tasks/<id> endpoint."""
    
    def test_update_task_title(self, client, sample_task):
        """Test updating task title."""
        task_id = sample_task['id']
        response = client.put(
            f'/api/v1/tasks/{task_id}',
            data=json.dumps({'title': 'Updated Title'}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['title'] == 'Updated Title'
    
    def test_update_task_status(self, client, sample_task):
        """Test updating task status."""
        task_id = sample_task['id']
        response = client.put(
            f'/api/v1/tasks/{task_id}',
            data=json.dumps({'status': 'completed'}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['status'] == 'completed'
        assert data['data']['completed_at'] is not None
    
    def test_update_task_all_fields(self, client, sample_task):
        """Test updating all task fields."""
        task_id = sample_task['id']
        response = client.put(
            f'/api/v1/tasks/{task_id}',
            data=json.dumps({
                'title': 'Fully Updated',
                'description': 'New description',
                'status': 'in_progress',
                'priority': 'urgent',
                'due_date': '2025-06-30T12:00:00'
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        data = response.get_json()
        task = data['data']
        assert task['title'] == 'Fully Updated'
        assert task['description'] == 'New description'
        assert task['status'] == 'in_progress'
        assert task['priority'] == 'urgent'
    
    def test_update_task_not_found(self, client):
        """Test updating a non-existing task."""
        response = client.put(
            '/api/v1/tasks/9999',
            data=json.dumps({'title': 'New'}),
            content_type='application/json'
        )
        
        assert response.status_code == 404
    
    def test_update_task_invalid_status(self, client, sample_task):
        """Test updating task with invalid status."""
        task_id = sample_task['id']
        response = client.put(
            f'/api/v1/tasks/{task_id}',
            data=json.dumps({'status': 'invalid'}),
            content_type='application/json'
        )
        
        assert response.status_code == 400


class TestTaskDelete:
    """Test cases for DELETE /api/v1/tasks/<id> endpoint."""
    
    def test_delete_task_success(self, client, sample_task):
        """Test deleting a task successfully."""
        task_id = sample_task['id']
        response = client.delete(f'/api/v1/tasks/{task_id}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'deleted' in data['message'].lower()
        
        # Verify task is deleted
        get_response = client.get(f'/api/v1/tasks/{task_id}')
        assert get_response.status_code == 404
    
    def test_delete_task_not_found(self, client):
        """Test deleting a non-existing task."""
        response = client.delete('/api/v1/tasks/9999')
        
        assert response.status_code == 404


class TestTaskComplete:
    """Test cases for POST /api/v1/tasks/<id>/complete endpoint."""
    
    def test_complete_task_success(self, client, sample_task):
        """Test marking a task as complete."""
        task_id = sample_task['id']
        response = client.post(f'/api/v1/tasks/{task_id}/complete')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['status'] == 'completed'
        assert 'completed' in data['message'].lower()
    
    def test_complete_task_not_found(self, client):
        """Test completing a non-existing task."""
        response = client.post('/api/v1/tasks/9999/complete')
        
        assert response.status_code == 404


class TestTaskCancel:
    """Test cases for POST /api/v1/tasks/<id>/cancel endpoint."""
    
    def test_cancel_task_success(self, client, sample_task):
        """Test marking a task as cancelled."""
        task_id = sample_task['id']
        response = client.post(f'/api/v1/tasks/{task_id}/cancel')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['status'] == 'cancelled'
        assert 'cancelled' in data['message'].lower()
    
    def test_cancel_task_not_found(self, client):
        """Test cancelling a non-existing task."""
        response = client.post('/api/v1/tasks/9999/cancel')
        
        assert response.status_code == 404


class TestTaskStats:
    """Test cases for GET /api/v1/tasks/stats endpoint."""
    
    def test_get_stats_empty(self, client):
        """Test getting stats with empty database."""
        response = client.get('/api/v1/tasks/stats')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['total'] == 0
    
    def test_get_stats_with_data(self, client, multiple_tasks):
        """Test getting stats with existing data."""
        response = client.get('/api/v1/tasks/stats')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['data']['total'] == 4
        assert data['data']['by_status']['pending'] == 2
        assert data['data']['by_status']['completed'] == 1