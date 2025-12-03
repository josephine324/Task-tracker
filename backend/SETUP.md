# Quick Setup Guide

## Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

## Step-by-Step Setup

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Create virtual environment
   python -m venv venv

   # Activate it
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run database migrations:**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create a superuser (optional):**
   ```bash
   python manage.py createsuperuser
   ```
   Follow the prompts to create an admin user.

6. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

7. **Access the API:**
   - API Base URL: `http://127.0.0.1:8000/api/`
   - Admin Panel: `http://127.0.0.1:8000/admin/`

## Testing the API

### 1. Register a User
```bash
POST http://127.0.0.1:8000/api/register/
Content-Type: application/json

{
  "username": "testuser",
  "email": "test@example.com",
  "password": "testpass123",
  "password2": "testpass123"
}
```

### 2. Login
```bash
POST http://127.0.0.1:8000/api/login/
Content-Type: application/json

{
  "username": "testuser",
  "password": "testpass123"
}
```

Save the `access` token from the response.

### 3. Create a Task
```bash
POST http://127.0.0.1:8000/api/tasks/
Authorization: Bearer <your_access_token>
Content-Type: application/json

{
  "title": "Complete project",
  "description": "Finish the Django API",
  "due_date": "2024-12-31",
  "priority": "High"
}
```

### 4. Create a Habit
```bash
POST http://127.0.0.1:8000/api/habits/
Authorization: Bearer <your_access_token>
Content-Type: application/json

{
  "name": "Exercise daily"
}
```

### 5. Mark Habit as Completed Today
```bash
POST http://127.0.0.1:8000/api/habits/<habit_id>/mark-today/
Authorization: Bearer <your_access_token>
```

### 6. Get Statistics
```bash
GET http://127.0.0.1:8000/api/stats/
Authorization: Bearer <your_access_token>
```

## Troubleshooting

- **Import errors**: Make sure the virtual environment is activated and all dependencies are installed.
- **Database errors**: Run `python manage.py migrate` again.
- **Port already in use**: Change the port with `python manage.py runserver 8001`

