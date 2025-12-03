"""
User Routes

This module handles user management operations.
Only accessible by admin users.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models import User

users_bp = Blueprint('users', __name__)


def is_admin():
    """Check if current user is an admin."""
    claims = get_jwt()
    return claims.get('role') == 'admin'


def admin_required(fn):
    """Decorator to require admin role."""
    from functools import wraps
    
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not is_admin():
            return jsonify({'error': 'Admin access required'}), 403
        return fn(*args, **kwargs)
    return wrapper


@users_bp.route('', methods=['GET'])
@jwt_required()
@admin_required
def get_users():
    """
    Get all users (admin only).
    ---
    tags:
      - Users
    security:
      - Bearer: []
    parameters:
      - name: page
        in: query
        type: integer
        default: 1
        description: Page number
      - name: per_page
        in: query
        type: integer
        default: 10
        description: Users per page
    responses:
      200:
        description: List of users
        schema:
          type: object
          properties:
            users:
              type: array
              items:
                type: object
            pagination:
              type: object
      401:
        description: Unauthorized
      403:
        description: Admin access required
    """
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)
    
    paginated_users = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'users': [user.to_dict() for user in paginated_users.items],
        'pagination': {
            'page': paginated_users.page,
            'per_page': paginated_users.per_page,
            'total_pages': paginated_users.pages,
            'total_items': paginated_users.total
        }
    }), 200


@users_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """
    Get a specific user.
    ---
    tags:
      - Users
    security:
      - Bearer: []
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: User details
      401:
        description: Unauthorized
      403:
        description: Permission denied
      404:
        description: User not found
    """
    current_user_id = int(get_jwt_identity())
    
    # Users can only view their own profile unless admin
    if user_id != current_user_id and not is_admin():
        return jsonify({'error': 'Permission denied'}), 403
    
    user = db.session.get(User, user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({'user': user.to_dict()}), 200


@users_bp.route('/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    """
    Update a user.
    ---
    tags:
      - Users
    security:
      - Bearer: []
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
      - in: body
        name: body
        schema:
          type: object
          properties:
            username:
              type: string
            email:
              type: string
            password:
              type: string
            role:
              type: string
              description: Only admin can change roles
    responses:
      200:
        description: User updated successfully
      400:
        description: Bad request
      401:
        description: Unauthorized
      403:
        description: Permission denied
      404:
        description: User not found
    """
    current_user_id = int(get_jwt_identity())
    
    # Users can only update their own profile unless admin
    if user_id != current_user_id and not is_admin():
        return jsonify({'error': 'Permission denied'}), 403
    
    user = db.session.get(User, user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Update username
    if 'username' in data:
        if User.query.filter(User.username == data['username'], User.id != user_id).first():
            return jsonify({'error': 'Username already taken'}), 400
        user.username = data['username']
    
    # Update email
    if 'email' in data:
        if User.query.filter(User.email == data['email'], User.id != user_id).first():
            return jsonify({'error': 'Email already registered'}), 400
        user.email = data['email']
    
    # Update password
    if 'password' in data:
        user.set_password(data['password'])
    
    # Only admin can update role
    if 'role' in data and is_admin():
        if data['role'] in ['admin', 'user']:
            user.role = data['role']
    
    db.session.commit()
    
    return jsonify({
        'message': 'User updated successfully',
        'user': user.to_dict()
    }), 200


@users_bp.route('/<int:user_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_user(user_id):
    """
    Delete a user (admin only).
    ---
    tags:
      - Users
    security:
      - Bearer: []
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: User deleted successfully
      401:
        description: Unauthorized
      403:
        description: Admin access required
      404:
        description: User not found
    """
    current_user_id = int(get_jwt_identity())
    
    # Prevent admin from deleting themselves
    if user_id == current_user_id:
        return jsonify({'error': 'Cannot delete your own account'}), 400
    
    user = db.session.get(User, user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({'message': 'User deleted successfully'}), 200
