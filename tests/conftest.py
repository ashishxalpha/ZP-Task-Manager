"""
Test Configuration

This module contains pytest fixtures and configuration for testing.
"""

import pytest
from app import create_app, db
from app.models import User, Task


@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
    
    yield app
    
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()


@pytest.fixture
def runner(app):
    """A test CLI runner for the app."""
    return app.test_cli_runner()


@pytest.fixture
def auth_headers(client, app):
    """Get authentication headers for a regular user."""
    # Register user via API
    client.post('/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'testpassword'
    })
    
    # Login and get token
    response = client.post('/auth/login', json={
        'email': 'test@example.com',
        'password': 'testpassword'
    })
    data = response.get_json()
    token = data['access_token']
    
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def admin_auth_headers(client, app):
    """Get authentication headers for an admin user."""
    # Register admin via API (we need to set role directly in DB after)
    with app.app_context():
        admin = User(username='adminuser', email='admin@example.com', role='admin')
        admin.set_password('adminpassword')
        db.session.add(admin)
        db.session.commit()
    
    # Login and get token
    response = client.post('/auth/login', json={
        'email': 'admin@example.com',
        'password': 'adminpassword'
    })
    data = response.get_json()
    token = data['access_token']
    
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def sample_task(app, auth_headers, client):
    """Create a sample task for testing."""
    response = client.post('/tasks', 
        json={'title': 'Sample Task', 'description': 'A test task'},
        headers=auth_headers
    )
    data = response.get_json()
    return data['task']
