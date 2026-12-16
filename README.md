# Django REST Framework (DRF) API

A backend REST API built with Django and Django REST Framework (DRF) to learn and implement production-style API development.

---

## Project Setup & Initialization Steps (From Scratch)

### 1. Create Project Directory & Virtual Environment
```powershell
mkdir my-drf-app
cd my-drf-app
python -m venv venv
```

Activate the virtual environment (Windows PowerShell):
```powershell
.\venv\Scripts\Activate.ps1
```
*(If PowerShell blocks script execution, run once: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`)*

---

### 2. Install Django & DRF
```powershell
pip install django djangorestframework
```
Verify installation:
```powershell
python -m django --version
```

---

### 3. Initialize Django Project (`config`)
```powershell
django-admin startproject config .
```
*(The `.` creates `manage.py` and `config/` in the current root directory without extra nesting.)*

---

### 4. Create a Feature App (`notes`)
```powershell
python manage.py startapp notes
```

Register both `rest_framework` and `notes` in `config/settings.py`:
```python
INSTALLED_APPS = [
    ...
    'rest_framework',
    'notes',
]
```

---

### 5. Create Database Model & Run Migrations
1. Define your model in `notes/models.py`.
2. Generate and apply database migrations:
```powershell
python manage.py makemigrations
python manage.py migrate
```
*(Optional) Create an admin user to inspect data at `/admin/`:*
```powershell
python manage.py createsuperuser
```

---

### 6. Build the API (Serializer → Views → URLs)
1. **`notes/serializers.py`** — Create a `ModelSerializer` to convert model objects to/from JSON.
2. **`notes/views.py`** — Create API views (e.g., `generics.ListCreateAPIView` and `generics.RetrieveUpdateDestroyAPIView`).
3. **`notes/urls.py`** — Define app-level routes (`''` and `'<int:pk>/'`).
4. **`config/urls.py`** — Connect app routes using `include('notes.urls')`:
   ```python
   path('api/notes/', include('notes.urls')),
   ```

---

### 7. Run the Development Server
```powershell
python manage.py runserver
```

Access the API in your browser or Postman:
- **List / Create Notes (`GET`, `POST`):** `http://127.0.0.1:8000/api/notes/`
- **Single Note (`GET`, `PUT`, `PATCH`, `DELETE`):** `http://127.0.0.1:8000/api/notes/1/`
- **Admin Panel:** `http://127.0.0.1:8000/admin/`

---

## Folder Structure Overview
```text
my-drf-app/
├── venv/                  # Isolated Python environment
├── manage.py              # Django CLI (runserver, migrate, startapp)
├── db.sqlite3             # Default SQLite database
├── config/                # Main project configuration
│   ├── settings.py        # Global settings & INSTALLED_APPS
│   └── urls.py            # Main URL router
└── notes/                 # Feature app
    ├── models.py          # Database schema (ORM)
    ├── serializers.py     # Validation & JSON conversion
    ├── views.py           # API request/response logic (Controllers)
    └── urls.py            # Feature-specific routes
```
