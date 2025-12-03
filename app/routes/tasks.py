"""
Task Routes

This module handles all CRUD operations for tasks.
Includes pagination, filtering, and authorization checks.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models import Task, User

tasks_bp = Blueprint('tasks', __name__)


def get_current_user():
    """Get the current user from JWT identity."""
    user_id = get_jwt_identity()
    return db.session.get(User, int(user_id))


def is_admin():
    """Check if current user is an admin."""
    claims = get_jwt()
    return claims.get('role') == 'admin'


@tasks_bp.route('', methods=['GET'])
def get_tasks():
    """
    Get all tasks with optional pagination and filtering.
    ---
    tags:
      - Tasks
    parameters:
      - name: page
        in: query
        type: integer
        default: 1
        description: Page number for pagination
      - name: per_page
        in: query
        type: integer
        default: 10
        description: Number of tasks per page (max 100)
      - name: completed
        in: query
        type: boolean
        description: Filter by completion status
      - name: user_id
        in: query
        type: integer
        description: Filter by user ID
    responses:
      200:
        description: List of tasks
        schema:
          type: object
          properties:
            tasks:
              type: array
              items:
                type: object
                properties:
                  id:
                    type: integer
                  title:
                    type: string
                  description:
                    type: string
                  completed:
                    type: boolean
                  created_at:
                    type: string
                  updated_at:
                    type: string
            pagination:
              type: object
              properties:
                page:
                  type: integer
                per_page:
                  type: integer
                total_pages:
                  type: integer
                total_items:
                  type: integer
    """
    # Pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = min(request.args.get('per_page', 10, type=int), 100)  # Max 100 per page
    
    # Build query
    query = Task.query
    
    # Filter by completed status
    completed = request.args.get('completed')
    if completed is not None:
        completed_bool = completed.lower() in ['true', '1', 'yes']
        query = query.filter_by(completed=completed_bool)
    
    # Filter by user_id
    user_id = request.args.get('user_id', type=int)
    if user_id:
        query = query.filter_by(user_id=user_id)
    
    # Order by created_at descending (newest first)
    query = query.order_by(Task.created_at.desc())
    
    # Paginate
    paginated_tasks = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'tasks': [task.to_dict() for task in paginated_tasks.items],
        'pagination': {
            'page': paginated_tasks.page,
            'per_page': paginated_tasks.per_page,
            'total_pages': paginated_tasks.pages,
            'total_items': paginated_tasks.total,
            'has_next': paginated_tasks.has_next,
            'has_prev': paginated_tasks.has_prev
        }
    }), 200


@tasks_bp.route('/<int:task_id>', methods=['GET'])
def get_task(task_id):
    """
    Get a specific task by ID.
    ---
    tags:
      - Tasks
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
    responses:
      200:
        description: Task details
        schema:
          type: object
          properties:
            task:
              type: object
              properties:
                id:
                  type: integer
                title:
                  type: string
                description:
                  type: string
                completed:
                  type: boolean
                created_at:
                  type: string
                updated_at:
                  type: string
                user_id:
                  type: integer
      404:
        description: Task not found
    """
    task = db.session.get(Task, task_id)
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    return jsonify({'task': task.to_dict()}), 200


@tasks_bp.route('', methods=['POST'])
@jwt_required()
def create_task():
    """
    Create a new task.
    ---
    tags:
      - Tasks
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - title
          properties:
            title:
              type: string
              example: Complete project documentation
            description:
              type: string
              example: Write comprehensive documentation for the API
            completed:
              type: boolean
              default: false
    responses:
      201:
        description: Task created successfully
        schema:
          type: object
          properties:
            message:
              type: string
            task:
              type: object
      400:
        description: Bad request - missing title
      401:
        description: Unauthorized - Invalid or missing token
    """
    current_user = get_current_user()
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    if 'title' not in data or not data['title'].strip():
        return jsonify({'error': 'Title is required'}), 400
    
    task = Task(
        title=data['title'].strip(),
        description=data.get('description', '').strip() if data.get('description') else None,
        completed=data.get('completed', False),
        user_id=current_user.id
    )
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify({
        'message': 'Task created successfully',
        'task': task.to_dict()
    }), 201


@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@jwt_required()
def update_task(task_id):
    """
    Update an existing task.
    ---
    tags:
      - Tasks
    security:
      - Bearer: []
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
      - in: body
        name: body
        required: true
        schema:
          type: object
          properties:
            title:
              type: string
              example: Updated task title
            description:
              type: string
              example: Updated task description
            completed:
              type: boolean
              example: true
    responses:
      200:
        description: Task updated successfully
        schema:
          type: object
          properties:
            message:
              type: string
            task:
              type: object
      400:
        description: Bad request
      401:
        description: Unauthorized
      403:
        description: Forbidden - Not task owner or admin
      404:
        description: Task not found
    """
    current_user = get_current_user()
    task = db.session.get(Task, task_id)
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    # Check if user is owner or admin
    if task.user_id != current_user.id and not is_admin():
        return jsonify({'error': 'Permission denied. You can only update your own tasks.'}), 403
    
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    # Update fields if provided
    if 'title' in data:
        if not data['title'].strip():
            return jsonify({'error': 'Title cannot be empty'}), 400
        task.title = data['title'].strip()
    
    if 'description' in data:
        task.description = data['description'].strip() if data['description'] else None
    
    if 'completed' in data:
        task.completed = bool(data['completed'])
    
    db.session.commit()
    
    return jsonify({
        'message': 'Task updated successfully',
        'task': task.to_dict()
    }), 200


@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@jwt_required()
def delete_task(task_id):
    """
    Delete a task.
    ---
    tags:
      - Tasks
    security:
      - Bearer: []
    parameters:
      - name: task_id
        in: path
        type: integer
        required: true
        description: Task ID
    responses:
      200:
        description: Task deleted successfully
        schema:
          type: object
          properties:
            message:
              type: string
      401:
        description: Unauthorized
      403:
        description: Forbidden - Not task owner or admin
      404:
        description: Task not found
    """
    current_user = get_current_user()
    task = db.session.get(Task, task_id)
    
    if not task:
        return jsonify({'error': 'Task not found'}), 404
    
    # Check if user is owner or admin
    if task.user_id != current_user.id and not is_admin():
        return jsonify({'error': 'Permission denied. You can only delete your own tasks.'}), 403
    
    db.session.delete(task)
    db.session.commit()
    
    return jsonify({'message': 'Task deleted successfully'}), 200
