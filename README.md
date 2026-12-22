# Auth-Practice API (FastAPI + Supabase)

A RESTful authentication API built with **Python**, **FastAPI**, and **Supabase Auth**. It handles user registration, JWT login, session logout, and reusable bearer-token middleware (`HTTPBearer` dependency) to protect private endpoints, complete with interactive Swagger UI documentation.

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
   Copy `.env.example` to `.env` and fill in your Supabase project credentials:
   ```bash
   cp .env.example .env
   ```
   ```env
   SUPABASE_URL=https://your-project-id.supabase.co
   SUPABASE_KEY=your-supabase-publishable-or-anon-key
   PORT=8000
   ```

## Run the Server

Start the FastAPI server on port **8000** with one command:

```bash
fastapi dev
```

Once running, open **`http://localhost:8000/docs`** to explore and test the API in Swagger UI.

## API Reference

| Method | Endpoint | Auth Required | Description |
| :--- | :--- | :---: | :--- |
| `POST` | `/auth/signup` | No | Registers a new user with `email` and `password` (`201 Created`). |
| `POST` | `/auth/login` | No | Authenticates a user and returns `access_token` and `refresh_token` (`200 OK`). |
| `POST` | `/auth/logout` | **Yes** (`Bearer`) | Signs out the current authenticated session (`204 No Content`). |
| `GET` | `/protected/profile` | **Yes** (`Bearer`) | Verifies the JWT and returns the user's `id`, `email`, and `created_at` (`200 OK`). |
| `GET` | `/protected/dashboard` | **Yes** (`Bearer`) | Protected route demonstrating reusable bearer-token dependency guard (`200 OK`). |
