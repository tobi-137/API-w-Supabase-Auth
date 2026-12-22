import os
from contextlib import asynccontextmanager
from dotenv import load_dotenv
from fastapi import FastAPI, Request
from supabase import create_client, Client
from fastapi.responses import JSONResponse

load_dotenv(override=True)

url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_KEY")
supabase: Client = create_client(url, key)

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Server running and connected to Supabase")
    yield

app = FastAPI(lifespan=lifespan)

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

@app.get("/protected/profile")
async def get_profile(request: Request):
    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return JSONResponse(
            status_code=401, 
            content={"error": "Access token required"}
        )

    parts = auth_header.split(" ")
    if len(parts) != 2 or parts[0] != "Bearer" or not parts[1].strip():
        return JSONResponse(
            status_code=401, 
            content={"error": "Access token required"}
        )

    token = parts[1].strip()

    try:
        res = supabase.auth.get_user(token)
        if not res or not res.user:
            return JSONResponse(
                status_code=401, 
                content={"error": "Invalid or expired token"}
            )

        user = res.user
        return JSONResponse(
            status_code=200,
            content={
                "id": user.id,
                "email": user.email,
                "created_at": str(user.created_at)
            }
        )
    except Exception:
        return JSONResponse(
            status_code=401, 
            content={"error": "Invalid or expired token"}
        )