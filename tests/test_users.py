"""
Test Cases for User Endpoints

This module contains tests for user management routes.
"""

import pytest


class TestGetUsers:
    """Tests for GET /users endpoint."""
    
    def test_get_users_admin_success(self, client, admin_auth_headers):
        """Test admin can get all users."""
        response = client.get('/users', headers=admin_auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'users' in data
        assert 'pagination' in data
    
    def test_get_users_non_admin_forbidden(self, client, auth_headers):
        """Test non-admin cannot get all users."""
        response = client.get('/users', headers=auth_headers)
        
        assert response.status_code == 403
    
    def test_get_users_no_auth(self, client):
        """Test unauthenticated request is rejected."""
        response = client.get('/users')
        
        assert response.status_code == 401


class TestGetUser:
    """Tests for GET /users/<id> endpoint."""
    
    def test_get_own_profile(self, client, auth_headers, app):
        """Test user can get their own profile."""
        from app.models import User
        with app.app_context():
            user = User.query.filter_by(email='test@example.com').first()
            user_id = user.id
        
        response = client.get(f'/users/{user_id}', headers=auth_headers)
        
        assert response.status_code == 200
        assert response.get_json()['user']['email'] == 'test@example.com'
    
    def test_get_other_user_forbidden(self, client, auth_headers, admin_auth_headers, app):
        """Test regular user cannot view other users."""
        from app.models import User
        with app.app_context():
            admin = User.query.filter_by(email='admin@example.com').first()
            admin_id = admin.id
        
        response = client.get(f'/users/{admin_id}', headers=auth_headers)
        
        assert response.status_code == 403
    
    def test_admin_can_view_any_user(self, client, auth_headers, admin_auth_headers, app):
        """Test admin can view any user."""
        from app.models import User
        with app.app_context():
            user = User.query.filter_by(email='test@example.com').first()
            user_id = user.id
        
        response = client.get(f'/users/{user_id}', headers=admin_auth_headers)
        
        assert response.status_code == 200


class TestUpdateUser:
    """Tests for PUT /users/<id> endpoint."""
    
    def test_update_own_profile(self, client, auth_headers, app):
        """Test user can update their own profile."""
        from app.models import User
        with app.app_context():
            user = User.query.filter_by(email='test@example.com').first()
            user_id = user.id
        
        response = client.put(f'/users/{user_id}',
            json={'username': 'updatedname'},
            headers=auth_headers
        )
        
        assert response.status_code == 200
        assert response.get_json()['user']['username'] == 'updatedname'
    
    def test_update_other_user_forbidden(self, client, auth_headers, admin_auth_headers, app):
        """Test regular user cannot update other users."""
        from app.models import User
        with app.app_context():
            admin = User.query.filter_by(email='admin@example.com').first()
            admin_id = admin.id
        
        response = client.put(f'/users/{admin_id}',
            json={'username': 'hacked'},
            headers=auth_headers
        )
        
        assert response.status_code == 403


class TestDeleteUser:
    """Tests for DELETE /users/<id> endpoint."""
    
    def test_delete_user_admin_success(self, client, auth_headers, admin_auth_headers, app):
        """Test admin can delete a user."""
        from app.models import User
        with app.app_context():
            user = User.query.filter_by(email='test@example.com').first()
            user_id = user.id
        
        response = client.delete(f'/users/{user_id}', headers=admin_auth_headers)
        
        assert response.status_code == 200
    
    def test_delete_user_non_admin_forbidden(self, client, auth_headers, app):
        """Test non-admin cannot delete users."""
        from app.models import User
        with app.app_context():
            user = User.query.filter_by(email='test@example.com').first()
            user_id = user.id
        
        response = client.delete(f'/users/{user_id}', headers=auth_headers)
        
        assert response.status_code == 403
    
    def test_admin_cannot_delete_self(self, client, admin_auth_headers, app):
        """Test admin cannot delete their own account."""
        from app.models import User
        with app.app_context():
            admin = User.query.filter_by(email='admin@example.com').first()
            admin_id = admin.id
        
        response = client.delete(f'/users/{admin_id}', headers=admin_auth_headers)
        
        assert response.status_code == 400
