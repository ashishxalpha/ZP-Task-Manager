"""
Task Manager API Application

This is the main entry point for the Task Manager API.
Run this file to start the Flask development server.
"""

from app import create_app, db
from app.models import User, Task

app = create_app()


@app.shell_context_processor
def make_shell_context():
    """
    Create shell context for flask shell command.
    Allows access to db, User, and Task models directly in the shell.
    """
    return {'db': db, 'User': User, 'Task': Task}


@app.cli.command('create-admin')
def create_admin():
    """Create an admin user."""
    import os
    from dotenv import load_dotenv
    load_dotenv()
    
    email = os.getenv('ADMIN_EMAIL', 'admin@taskmanager.com')
    password = os.getenv('ADMIN_PASSWORD', 'admin123')
    
    with app.app_context():
        existing_admin = User.query.filter_by(email=email).first()
        if existing_admin:
            print(f"Admin user with email {email} already exists.")
            return
        
        admin = User(
            username='admin',
            email=email,
            role='admin'
        )
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        print(f"Admin user created successfully!")
        print(f"Email: {email}")
        print(f"Password: {password}")


@app.cli.command('init-db')
def init_db():
    """Initialize the database."""
    with app.app_context():
        db.create_all()
        print("Database initialized successfully!")


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
