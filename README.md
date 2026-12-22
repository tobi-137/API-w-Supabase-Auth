# Auth-Practice API (FastAPI + Supabase)

A RESTful authentication and authorization API built with **Python**, **FastAPI**, and **Supabase Auth**. It implements user signup, JWT login, token refresh, session logout, role-based access control (`403 Forbidden`), and a reusable `HTTPBearer` dependency guard with interactive Swagger UI documentation.

## Setup & Environment Variables

1. **Clone the repository and enter the project folder:**
   ```bash
   git clone https://github.com/tobi-137/API-w-Supabase-Auth
   cd auth-practice
   ```

2. **Create and activate a virtual environment, then install dependencies:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure your environment variables:**
   Copy `.env.example` to `.env` and add your Supabase project credentials:
   ```bash
   cp .env.example .env
   ```
   ```env
   SUPABASE_URL=https://supabase.co
   SUPABASE_KEY=your-supabase-publishable-or-anon-key
   PORT=8000
   ADMIN_EMAIL=admin@example.com
   ```

## Run the Server

Start the FastAPI server on port **8000** with one command:

```bash
uvicorn main:app --reload --port 8000
```

Once running, open **`http://localhost:8000/docs`** to explore and test the endpoints in Swagger UI.

## API Reference

| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `POST` | `/auth/signup` | No | Registers a new user with `email` and `password` (`201 Created`). |
| `POST` | `/auth/login` | No | Authenticates a user and returns `access_token` and `refresh_token` (`200 OK`). |
| `POST` | `/auth/refresh` | No | Exchanges a valid `refresh_token` for a new `access_token` and `refresh_token` (`200 OK`). |
| `POST` | `/auth/logout` | **Yes** (`Bearer`) | Signs out the current authenticated session (`204 No Content`). |
| `GET` | `/protected/profile` | **Yes** (`Bearer`) | Verifies the JWT and returns the user's `id`, `email`, and `created_at` (`200 OK`). |
| `GET` | `/protected/dashboard` | **Yes** (`Bearer`) | Protected route demonstrating the reusable bearer-token dependency guard (`200 OK`). |
| `GET` | `/protected/admin` | **Yes** (`Bearer` + Admin) | Admin-only endpoint; returns `200 OK` for authorized admins or `403 Forbidden` for regular users. |

## JWT Notes

A JWT payload is Base64Url-encoded JSON containing user claims such as `sub` (user ID), `email`, `role`, and `exp` (expiration timestamp). Because Base64Url is encoding rather than encryption, anyone with the token can decode and read its payload—meaning sensitive secrets or passwords must never be stored inside a JWT.