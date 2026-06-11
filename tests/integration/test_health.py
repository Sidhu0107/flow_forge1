"""
Integration Tests for Health Endpoints
"""

import pytest


class TestHealthEndpoints:
    """Test cases for health check endpoints."""
    
    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/health')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'healthy'
        assert data['service'] == 'task-management-api'
    
    def test_readiness_check(self, client):
        """Test readiness check endpoint."""
        response = client.get('/ready')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['status'] == 'ready'
    
    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get('/')
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'Task Management API' in data['message']
        assert 'version' in data