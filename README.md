# Task Manager API

A RESTful API for a task manager application built with Flask. This API allows users to perform CRUD operations on tasks with user authentication and authorization.

## Features

- **User Authentication**: JWT-based authentication for secure access
- **CRUD Operations**: Create, Read, Update, and Delete tasks
- **User Roles**: Admin and regular user roles with different permissions
- **Pagination**: Paginated task listings for efficient data retrieval
- **Filtering**: Filter tasks by completion status
- **API Documentation**: Interactive Swagger UI documentation

## Tech Stack

- **Framework**: Flask 3.0
- **Database**: SQLite (development), PostgreSQL (production)
- **Authentication**: JWT (JSON Web Tokens)
- **Documentation**: Swagger/OpenAPI via Flasgger
- **Testing**: Pytest

## Project Structure

```
task-manager-api/
├── app/
│   ├── __init__.py          # Application factory
│   ├── models.py             # Database models (User, Task)
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py           # Authentication endpoints
│   │   ├── tasks.py          # Task CRUD endpoints
│   │   └── users.py          # User management endpoints
│   └── utils/
│       ├── __init__.py
│       └── error_handlers.py # Centralized error handling
├── tests/
│   ├── __init__.py
│   ├── conftest.py           # Test fixtures
│   ├── test_auth.py          # Auth endpoint tests
│   ├── test_tasks.py         # Task endpoint tests
│   └── test_users.py         # User endpoint tests
├── config.py                 # Configuration classes
├── run.py                    # Application entry point
├── requirements.txt          # Dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Installation

### Prerequisites

- Python 3.9 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd task-manager-api
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env file with your settings
   ```

5. **Initialize the database**
   ```bash
   flask init-db
   ```

6. **Create an admin user (optional)**
   ```bash
   flask create-admin
   ```

## Running the Application

### Development Server

```bash
python run.py
```

Or using Flask CLI:
```bash
flask run
```

The API will be available at `http://localhost:5000`

### API Documentation

Access the Swagger UI documentation at:
```
http://localhost:5000/docs/
```

## API Endpoints

### Authentication

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/auth/register` | Register a new user | No |
| POST | `/auth/login` | Login and get access token | No |
| GET | `/auth/me` | Get current user info | Yes |

### Tasks

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/tasks` | Get all tasks (paginated) | No |
| GET | `/tasks/{id}` | Get a specific task | No |
| POST | `/tasks` | Create a new task | Yes |
| PUT | `/tasks/{id}` | Update a task | Yes (owner/admin) |
| DELETE | `/tasks/{id}` | Delete a task | Yes (owner/admin) |

### Users (Admin Only)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/users` | Get all users | Yes (admin) |
| GET | `/users/{id}` | Get a specific user | Yes (owner/admin) |
| PUT | `/users/{id}` | Update a user | Yes (owner/admin) |
| DELETE | `/users/{id}` | Delete a user | Yes (admin) |

## API Usage Examples

### Register a User

```bash
curl -X POST http://localhost:5000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

**Response:**
```json
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "role": "user",
    "created_at": "2024-01-15T10:30:00"
  }
}
```

### Login

```bash
curl -X POST http://localhost:5000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

**Response:**
```json
{
  "message": "Login successful",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "role": "user"
  }
}
```

### Create a Task

```bash
curl -X POST http://localhost:5000/tasks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_access_token>" \
  -d '{
    "title": "Complete API documentation",
    "description": "Write comprehensive documentation for all endpoints"
  }'
```

**Response:**
```json
{
  "message": "Task created successfully",
  "task": {
    "id": 1,
    "title": "Complete API documentation",
    "description": "Write comprehensive documentation for all endpoints",
    "completed": false,
    "created_at": "2024-01-15T10:35:00",
    "updated_at": "2024-01-15T10:35:00",
    "user_id": 1
  }
}
```

### Get All Tasks (with pagination and filtering)

```bash
# Get first page with 10 items
curl http://localhost:5000/tasks?page=1&per_page=10

# Filter by completed status
curl http://localhost:5000/tasks?completed=true

# Filter by user
curl http://localhost:5000/tasks?user_id=1
```

**Response:**
```json
{
  "tasks": [
    {
      "id": 1,
      "title": "Complete API documentation",
      "description": "Write comprehensive documentation",
      "completed": false,
      "created_at": "2024-01-15T10:35:00",
      "updated_at": "2024-01-15T10:35:00",
      "user_id": 1
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 10,
    "total_pages": 1,
    "total_items": 1,
    "has_next": false,
    "has_prev": false
  }
}
```

### Update a Task

```bash
curl -X PUT http://localhost:5000/tasks/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <your_access_token>" \
  -d '{
    "completed": true
  }'
```

### Delete a Task

```bash
curl -X DELETE http://localhost:5000/tasks/1 \
  -H "Authorization: Bearer <your_access_token>"
```

## Running Tests

### Run all tests
```bash
pytest
```

### Run with coverage report
```bash
pytest --cov=app --cov-report=html
```

### Run specific test file
```bash
pytest tests/test_tasks.py -v
```

### Run specific test class
```bash
pytest tests/test_tasks.py::TestCreateTask -v
```

## User Roles and Permissions

### Regular User
- Can register and login
- Can create tasks
- Can view all tasks
- Can update/delete their own tasks only
- Can view/update their own profile

### Admin User
- All regular user permissions
- Can view all users
- Can update/delete any user
- Can update/delete any task
- Can change user roles

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `FLASK_ENV` | Environment (development/production) | development |
| `SECRET_KEY` | Flask secret key | - |
| `JWT_SECRET_KEY` | JWT signing key | - |
| `DATABASE_URL` | Database connection string | sqlite:///taskmanager.db |
| `JWT_ACCESS_TOKEN_EXPIRES` | Token expiration in seconds | 3600 |

## Error Handling

The API returns consistent error responses:

```json
{
  "error": "Error type",
  "message": "Detailed error message"
}
```

Common HTTP status codes:
- `200`: Success
- `201`: Created
- `400`: Bad Request
- `401`: Unauthorized
- `403`: Forbidden
- `404`: Not Found
- `500`: Internal Server Error

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License.
