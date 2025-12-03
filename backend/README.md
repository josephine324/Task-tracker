# Task and Habit Tracker API

A Django REST Framework API for managing tasks and tracking habits with productivity statistics.

## Features

### User Authentication
- Register account
- Login & Logout
- Token-based authentication using JWT
- Secure user-specific data

### Task Management
- Create, read, update, and delete tasks
- Mark tasks as completed
- Filter tasks by:
  - Due date
  - Completion status
  - Priority (High, Medium, Low)
- Search tasks by title and description

### Habit Management
- Add habits to track daily
- Mark habits as "completed for today"
- Track current and longest streaks
- View habit completion history

### Productivity Statistics
- Number of completed tasks in the last 7 days
- Total tasks and habits completed
- Longest habit streak
- Weekly/monthly progress stats

## Installation

1. **Create a virtual environment:**
```bash
python -m venv venv
```

2. **Activate the virtual environment:**
   - On Windows:
   ```bash
   venv\Scripts\activate
   ```
   - On macOS/Linux:
   ```bash
   source venv/bin/activate
   ```

3. **Install dependencies:**
```bash
cd backend
pip install -r requirements.txt
```

4. **Run migrations:**
```bash
python manage.py makemigrations
python manage.py migrate
```

5. **Create a superuser (optional, for admin access):**
```bash
python manage.py createsuperuser
```

6. **Run the development server:**
```bash
python manage.py runserver
```

The API will be available at `http://127.0.0.1:8000/api/`

## API Endpoints

### Authentication

- **POST** `/api/register/` - Register a new user
  ```json
  {
    "username": "user123",
    "email": "user@example.com",
    "password": "securepassword",
    "password2": "securepassword",
    "first_name": "John",
    "last_name": "Doe"
  }
  ```

- **POST** `/api/login/` - Login and get JWT tokens
  ```json
  {
    "username": "user123",
    "password": "securepassword"
  }
  ```
  Returns:
  ```json
  {
    "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
  ```

- **POST** `/api/logout/` - Logout (blacklist refresh token)
  ```json
  {
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
  ```

- **POST** `/api/token/refresh/` - Refresh access token
  ```json
  {
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
  }
  ```

### Tasks

All task endpoints require authentication. Include the JWT token in the Authorization header:
```
Authorization: Bearer <access_token>
```

- **GET** `/api/tasks/` - List all tasks (with filtering)
  - Query parameters:
    - `is_completed=true/false` - Filter by completion status
    - `priority=High/Medium/Low` - Filter by priority
    - `due_date=YYYY-MM-DD` - Filter by due date
    - `search=keyword` - Search in title and description
    - `ordering=-due_date` - Order by field

- **POST** `/api/tasks/` - Create a new task
  ```json
  {
    "title": "Complete project",
    "description": "Finish the Django API",
    "due_date": "2024-12-31",
    "priority": "High"
  }
  ```

- **GET** `/api/tasks/<id>/` - Retrieve a specific task

- **PUT** `/api/tasks/<id>/` - Update a task (full update)

- **PATCH** `/api/tasks/<id>/` - Partially update a task

- **PATCH** `/api/tasks/<id>/complete/` - Mark a task as completed

- **DELETE** `/api/tasks/<id>/` - Delete a task

### Habits

All habit endpoints require authentication.

- **GET** `/api/habits/` - List all habits

- **POST** `/api/habits/` - Create a new habit
  ```json
  {
    "name": "Exercise daily"
  }
  ```

- **GET** `/api/habits/<id>/` - Retrieve a specific habit

- **PUT** `/api/habits/<id>/` - Update a habit

- **PATCH** `/api/habits/<id>/` - Partially update a habit

- **DELETE** `/api/habits/<id>/` - Delete a habit

- **POST** `/api/habits/<id>/mark-today/` - Mark habit as completed for today

- **GET** `/api/habits/<id>/history/` - Get habit completion history with logs

### Statistics

- **GET** `/api/stats/` - Get productivity statistics
  Returns:
  ```json
  {
    "tasks": {
      "total": 10,
      "completed": 7,
      "completed_this_week": 5,
      "completed_this_month": 7
    },
    "habits": {
      "total": 3,
      "completed_today": 2
    },
    "streaks": {
      "longest_habit_streak": 15
    },
    "summary": {
      "total_tasks_and_habits_completed": 25
    }
  }
  ```

## Testing with Postman

1. **Register a new user:**
   - Method: POST
   - URL: `http://127.0.0.1:8000/api/register/`
   - Body: JSON with user credentials

2. **Login:**
   - Method: POST
   - URL: `http://127.0.0.1:8000/api/login/`
   - Body: JSON with username and password
   - Copy the `access` token from the response

3. **Access protected endpoints:**
   - Add header: `Authorization: Bearer <access_token>`
   - Now you can create tasks, habits, and access statistics

## Project Structure

```
backend/
├── api/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
├── tasktracker/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── manage.py
├── requirements.txt
└── README.md
```

## Models

### Task
- `user` - ForeignKey to User
- `title` - CharField (max 200)
- `description` - TextField (optional)
- `due_date` - DateField
- `is_completed` - BooleanField
- `priority` - CharField (High, Medium, Low)
- `created_at` - DateTimeField
- `updated_at` - DateTimeField

### Habit
- `user` - ForeignKey to User
- `name` - CharField (max 200)
- `created_at` - DateTimeField

### HabitLog
- `habit` - ForeignKey to Habit
- `date` - DateField
- `completed` - BooleanField
- `created_at` - DateTimeField

## Notes

- All endpoints except `/api/register/` and `/api/login/` require authentication
- JWT access tokens expire after 1 hour (configurable in settings)
- Refresh tokens expire after 7 days
- The API uses SQLite by default (changeable in settings.py)
- CORS is configured for localhost:3000 (for frontend integration)

