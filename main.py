import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv

from supabase import create_client, Client

from fastapi import FastAPI, Request, Depends, HTTPException, Response
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

load_dotenv(override=True)

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)

ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL")

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Server running and connected to Supabase")
    yield

app = FastAPI(lifespan=lifespan)

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})

@app.get("/")
async def read_root():
    return {"status": "Server running and connected to Supabase"}

@app.post("/auth/signup")
async def signup(request: Request):
    try:
        data = await request.json()
    except Exception as e:
        return JSONResponse(
            status_code=400, 
            content={"error": "Invalid JSON body"}
        )

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return JSONResponse(
            status_code=400,
            content={"error": "Email and password are required"}
        )

    try:
        response = supabase.auth.sign_up({
            "email": email,
            "password": password
        })
        return JSONResponse(
            status_code=201,
            content=response.user.model_dump(mode="json")
        )
    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={"error": "Error creating user"}
        )

@app.post("/auth/login")
async def login(request: Request):
    try:
        data = await request.json()
    except Exception as e:
        return JSONResponse(
            status_code=400, 
            content={"error": "Invalid JSON body"}
        )
    
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return JSONResponse(
            status_code=400,
            content={"error": "Email and password are required"}
        )

    try:
        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
        return JSONResponse(
            status_code=200,
            content={
                "access_token": response.session.access_token,
                "refresh_token": response.session.refresh_token
            }
        )
    except Exception as e:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid login credentials"}
        )

@app.get("/public/info")
async def get_public_info():
    return {"message": "This is public information"}

security = HTTPBearer(auto_error=False)

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    if not credentials or credentials.scheme != "Bearer" or not credentials.credentials.strip():
        raise HTTPException(status_code=401, detail="Access token required")

    token = credentials.credentials.strip()

    try:
        res = supabase.auth.get_user(token)
        if not res or not res.user:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        return res.user
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@app.get("/protected/profile")
async def get_profile(user: dict = Depends(get_current_user)):
    return {
        "id": user.id,
        "email": user.email,
        "created_at": str(user.created_at),
    }

@app.post("/auth/logout")
def logout(user=Depends(get_current_user)):
    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    return Response(
        status_code=204
    )

@app.get("/protected/dashboard")
def get_dashboard(user=Depends(get_current_user)):
    return {
        "message": f"Welcome to your dashboard, {user.email}",
        "user_id": user.id,
    }

@app.get("/protected/admin")
def get_admin_panel(user=Depends(get_current_user)):
    print(ADMIN_EMAIL)
    if user.email != ADMIN_EMAIL:
        raise HTTPException(status_code=403, detail="Forbidden: admin access only")

    return {
        "message": f"Welcome to the admin panel, {user.email}",
        "role": "admin",
    }

@app.post("/auth/refresh")
async def refresh_token(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"error": "Invalid JSON body"})

    token = body.get("refresh_token")
    if not token:
        return JSONResponse(status_code=400, content={"error": "refresh_token is required"})

    try:
        res = supabase.auth.refresh_session(token)
        return JSONResponse(
            status_code=200,
            content={
                "access_token": res.session.access_token,
                "refresh_token": res.session.refresh_token,
            },
        )
    except Exception:
        return JSONResponse(status_code=401, content={"error": "Invalid or expired refresh token"})
