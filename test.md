# Custom JWT Authentication — Step-by-Step API Testing Guide

Make sure the development server is running before testing:
```powershell
cd my-drf-app
.\venv\Scripts\Activate.ps1
python manage.py runserver
```

Base URL: `http://127.0.0.1:8000`

---

## Test 1: Register a New User (`POST`)
- **URL:** `http://127.0.0.1:8000/api/auth/register/`
- **Authorization:** `No Auth`
- **Body (`raw` → `JSON`):**
  ```json
  {
    "username": "arpit2",
    "email": "arpit2@test.com",
    "password": "mypassword123",
    "phone": "9876543210",
    "role": "user"
  }
  ```
- **Expected Result (`201 Created`):**
  - Returns `"message": "User registered successfully"`, `access` token, `refresh` token, and `user` details.
  - `refresh_token` is saved in the `users_customuser` database table.
- **Extra Negative Tests:**
  - Send the same `email` or `username` again → **`400 Bad Request`**.
  - Omit `username`, `email`, or `password` → **`400 Bad Request`**.

---

## Test 2: Login (`POST`)
- **URL:** `http://127.0.0.1:8000/api/auth/login/`
- **Authorization:** `No Auth`
- **Body (`raw` → `JSON`):**
  ```json
  {
    "email": "arpit2@test.com",
    "password": "mypassword123"
  }
  ```
- **Expected Result (`200 OK`):**
  - Returns new `access` and `refresh` tokens along with `user` info (`id`, `username`, `email`, `role`).
  - Copy both `access` and `refresh` tokens for the next tests.
- **Negative Test:**
  - Send wrong password → **`401 Unauthorized`** (`"Galat email ya password"`).

---

## Test 3: Refresh Access Token (`POST`)
- **URL:** `http://127.0.0.1:8000/api/auth/refresh/`
- **Authorization:** `No Auth`
- **Body (`raw` → `JSON`):**
  ```json
  {
    "refresh": "<paste_refresh_token_from_login>"
  }
  ```
- **Expected Result (`200 OK`):**
  - Returns a **new `access`** token and a **new `refresh`** token (Token Rotation).
  - The old `refresh` token is replaced in the database and will no longer work.
- **Negative Test (Token Rotation Check):**
  - Send the **old** `refresh` token again → **`401 Unauthorized`** (`"Token revoke ho chuka hai, dobara login karo"`).

---

## Test 4: Logout Without Token (`POST` — Security Check)
- **URL:** `http://127.0.0.1:8000/api/auth/logout/`
- **Authorization:** `No Auth`
- **Expected Result (`401` / `403`):**
  - Rejected because `IsAuthenticated` requires a valid `Bearer` access token.

---

## Test 5: Logout With Valid Access Token (`POST`)
- **URL:** `http://127.0.0.1:8000/api/auth/logout/`
- **Authorization:** `Bearer Token` → paste your latest **`access`** token
  *(Or Header: `Authorization: Bearer <access_token>`)*
- **Expected Result (`200 OK`):**
  - Returns `{"message": "Logged out successfully"}`.
  - In the database (`users_customuser`), `refresh_token` is now set to `NULL`.

---

## Test 6: Try Refreshing After Logout (`POST` — Revocation Check)
- **URL:** `http://127.0.0.1:8000/api/auth/refresh/`
- **Authorization:** `No Auth`
- **Body (`raw` → `JSON`):**
  ```json
  {
    "refresh": "<paste_latest_refresh_token>"
  }
  ```
- **Expected Result (`401 Unauthorized`):**
  - Returns `{"error": "Token revoke ho chuka hai, dobara login karo"}` because `refresh_token` in DB is `NULL`.
