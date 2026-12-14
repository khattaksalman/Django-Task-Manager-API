# Task Manager API

A RESTful Task Management API built with Python, Django REST Framework, and MySQL. It allows users to manage their tasks and categories securely through JWT authentication.

## Features

- User registration and JWT authentication
- Access and refresh tokens
- Create, read, update, and delete tasks
- Category management
- User-specific data isolation
- Task filtering by status, priority, category, and due date
- Search tasks by title and description
- Ordering and pagination
- Task statistics and completion rate
- Due date validation
- Swagger API documentation
- Automated testing with pytest

## Tech Stack

- Python
- Django
- Django REST Framework
- MySQL
- Simple JWT
- django-filter
- drf-spectacular
- pytest
- pytest-django
- pytest-cov

## Project Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd TaskManager
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment

## API Documentation

The API documentation is available through Swagger UI.

![Task Manager API Swagger Documentation](screenshots/swagger-api.png)