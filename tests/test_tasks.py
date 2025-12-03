"""
Test Cases for Task Endpoints

This module contains comprehensive tests for task CRUD operations.
"""

import pytest


class TestGetTasks:
    """Tests for GET /tasks endpoint."""
    
    def test_get_tasks_empty(self, client):
        """Test getting tasks when none exist."""
        response = client.get('/tasks')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['tasks'] == []
        assert 'pagination' in data
    
    def test_get_tasks_with_data(self, client, auth_headers):
        """Test getting tasks when some exist."""
        # Create a task first
        client.post('/tasks', 
            json={'title': 'Test Task'},
            headers=auth_headers
        )
        
        response = client.get('/tasks')
        
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['tasks']) == 1
        assert data['tasks'][0]['title'] == 'Test Task'
    
    def test_get_tasks_pagination(self, client, auth_headers):
        """Test pagination for tasks."""
        # Create multiple tasks
        for i in range(15):
            client.post('/tasks',
                json={'title': f'Task {i}'},
                headers=auth_headers
            )
        
        # Get first page
        response = client.get('/tasks?page=1&per_page=10')
        data = response.get_json()
        
        assert response.status_code == 200
        assert len(data['tasks']) == 10
        assert data['pagination']['total_items'] == 15
        assert data['pagination']['total_pages'] == 2
        assert data['pagination']['has_next'] == True
    
    def test_get_tasks_filter_completed(self, client, auth_headers):
        """Test filtering tasks by completed status."""
        # Create completed and incomplete tasks
        client.post('/tasks',
            json={'title': 'Completed Task', 'completed': True},
            headers=auth_headers
        )
        client.post('/tasks',
            json={'title': 'Incomplete Task', 'completed': False},
            headers=auth_headers
        )
        
        # Filter for completed
        response = client.get('/tasks?completed=true')
        data = response.get_json()
        
        assert response.status_code == 200
        assert len(data['tasks']) == 1
        assert data['tasks'][0]['completed'] == True


class TestGetTask:
    """Tests for GET /tasks/<id> endpoint."""
    
    def test_get_task_success(self, client, sample_task):
        """Test getting a specific task."""
        task_id = sample_task['id']
        response = client.get(f'/tasks/{task_id}')
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['task']['id'] == task_id
        assert data['task']['title'] == 'Sample Task'
    
    def test_get_task_not_found(self, client):
        """Test getting non-existent task."""
        response = client.get('/tasks/99999')
        
        assert response.status_code == 404
        assert 'Task not found' in response.get_json()['error']


class TestCreateTask:
    """Tests for POST /tasks endpoint."""
    
    def test_create_task_success(self, client, auth_headers):
        """Test creating a task successfully."""
        response = client.post('/tasks',
            json={
                'title': 'New Task',
                'description': 'Task description'
            },
            headers=auth_headers
        )
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['task']['title'] == 'New Task'
        assert data['task']['description'] == 'Task description'
        assert data['task']['completed'] == False
    
    def test_create_task_no_auth(self, client):
        """Test creating task without authentication."""
        response = client.post('/tasks',
            json={'title': 'New Task'}
        )
        
        assert response.status_code == 401
    
    def test_create_task_missing_title(self, client, auth_headers):
        """Test creating task without title."""
        response = client.post('/tasks',
            json={'description': 'No title'},
            headers=auth_headers
        )
        
        assert response.status_code == 400
        assert 'Title is required' in response.get_json()['error']
    
    def test_create_task_empty_title(self, client, auth_headers):
        """Test creating task with empty title."""
        response = client.post('/tasks',
            json={'title': '   '},
            headers=auth_headers
        )
        
        assert response.status_code == 400


class TestUpdateTask:
    """Tests for PUT /tasks/<id> endpoint."""
    
    def test_update_task_success(self, client, auth_headers, sample_task):
        """Test updating a task successfully."""
        task_id = sample_task['id']
        response = client.put(f'/tasks/{task_id}',
            json={
                'title': 'Updated Title',
                'completed': True
            },
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['task']['title'] == 'Updated Title'
        assert data['task']['completed'] == True
    
    def test_update_task_no_auth(self, client, sample_task):
        """Test updating task without authentication."""
        task_id = sample_task['id']
        response = client.put(f'/tasks/{task_id}',
            json={'title': 'Updated'}
        )
        
        assert response.status_code == 401
    
    def test_update_task_not_found(self, client, auth_headers):
        """Test updating non-existent task."""
        response = client.put('/tasks/99999',
            json={'title': 'Updated'},
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    def test_update_task_not_owner(self, client, sample_task):
        """Test updating task by non-owner."""
        # Create another user
        client.post('/auth/register', json={
            'username': 'otheruser',
            'email': 'other@example.com',
            'password': 'password123'
        })
        
        # Login as other user
        login_response = client.post('/auth/login', json={
            'email': 'other@example.com',
            'password': 'password123'
        })
        other_token = login_response.get_json()['access_token']
        other_headers = {'Authorization': f'Bearer {other_token}'}
        
        # Try to update task owned by first user
        task_id = sample_task['id']
        response = client.put(f'/tasks/{task_id}',
            json={'title': 'Hacked'},
            headers=other_headers
        )
        
        assert response.status_code == 403


class TestDeleteTask:
    """Tests for DELETE /tasks/<id> endpoint."""
    
    def test_delete_task_success(self, client, auth_headers, sample_task):
        """Test deleting a task successfully."""
        task_id = sample_task['id']
        response = client.delete(f'/tasks/{task_id}', headers=auth_headers)
        
        assert response.status_code == 200
        
        # Verify task is deleted
        get_response = client.get(f'/tasks/{task_id}')
        assert get_response.status_code == 404
    
    def test_delete_task_no_auth(self, client, sample_task):
        """Test deleting task without authentication."""
        task_id = sample_task['id']
        response = client.delete(f'/tasks/{task_id}')
        
        assert response.status_code == 401
    
    def test_delete_task_not_found(self, client, auth_headers):
        """Test deleting non-existent task."""
        response = client.delete('/tasks/99999', headers=auth_headers)
        
        assert response.status_code == 404
    
    def test_delete_task_admin_can_delete_any(self, client, sample_task, admin_auth_headers):
        """Test that admin can delete any task."""
        task_id = sample_task['id']
        response = client.delete(f'/tasks/{task_id}', headers=admin_auth_headers)
        
        assert response.status_code == 200
