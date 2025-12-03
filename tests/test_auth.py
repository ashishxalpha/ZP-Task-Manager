"""
Test Cases for Authentication Endpoints

This module contains comprehensive tests for auth routes.
"""

import pytest


class TestAuthRegister:
    """Tests for user registration endpoint."""
    
    def test_register_success(self, client):
        """Test successful user registration."""
        response = client.post('/auth/register', json={
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 201
        data = response.get_json()
        assert data['message'] == 'User registered successfully'
        assert data['user']['username'] == 'newuser'
        assert data['user']['email'] == 'newuser@example.com'
        assert 'password' not in data['user']
    
    def test_register_missing_fields(self, client):
        """Test registration with missing required fields."""
        response = client.post('/auth/register', json={
            'username': 'testuser'
        })
        
        assert response.status_code == 400
        assert 'error' in response.get_json()
    
    def test_register_duplicate_email(self, client, app):
        """Test registration with existing email."""
        # First registration
        client.post('/auth/register', json={
            'username': 'user1',
            'email': 'duplicate@example.com',
            'password': 'password123'
        })
        
        # Second registration with same email
        response = client.post('/auth/register', json={
            'username': 'user2',
            'email': 'duplicate@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 400
        assert 'Email already registered' in response.get_json()['error']
    
    def test_register_duplicate_username(self, client):
        """Test registration with existing username."""
        # First registration
        client.post('/auth/register', json={
            'username': 'sameuser',
            'email': 'user1@example.com',
            'password': 'password123'
        })
        
        # Second registration with same username
        response = client.post('/auth/register', json={
            'username': 'sameuser',
            'email': 'user2@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 400
        assert 'Username already taken' in response.get_json()['error']


class TestAuthLogin:
    """Tests for user login endpoint."""
    
    def test_login_success(self, client):
        """Test successful login."""
        # Register user first
        client.post('/auth/register', json={
            'username': 'loginuser',
            'email': 'login@example.com',
            'password': 'password123'
        })
        
        # Login
        response = client.post('/auth/login', json={
            'email': 'login@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'access_token' in data
        assert data['user']['email'] == 'login@example.com'
    
    def test_login_invalid_email(self, client):
        """Test login with non-existent email."""
        response = client.post('/auth/login', json={
            'email': 'nonexistent@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 401
        assert 'Invalid email or password' in response.get_json()['error']
    
    def test_login_invalid_password(self, client):
        """Test login with wrong password."""
        # Register user first
        client.post('/auth/register', json={
            'username': 'wrongpassuser',
            'email': 'wrongpass@example.com',
            'password': 'correctpassword'
        })
        
        # Login with wrong password
        response = client.post('/auth/login', json={
            'email': 'wrongpass@example.com',
            'password': 'wrongpassword'
        })
        
        assert response.status_code == 401
        assert 'Invalid email or password' in response.get_json()['error']
    
    def test_login_missing_fields(self, client):
        """Test login with missing fields."""
        response = client.post('/auth/login', json={
            'email': 'test@example.com'
        })
        
        assert response.status_code == 400


class TestAuthMe:
    """Tests for current user endpoint."""
    
    def test_get_current_user_success(self, client, auth_headers):
        """Test getting current user with valid token."""
        response = client.get('/auth/me', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'user' in data
        assert data['user']['email'] == 'test@example.com'
    
    def test_get_current_user_no_token(self, client):
        """Test getting current user without token."""
        response = client.get('/auth/me')
        
        assert response.status_code == 401
    
    def test_get_current_user_invalid_token(self, client):
        """Test getting current user with invalid token."""
        response = client.get('/auth/me', headers={
            'Authorization': 'Bearer invalid_token_here'
        })
        
        assert response.status_code == 422
