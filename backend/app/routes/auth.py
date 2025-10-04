# backend/app/routes/auth.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import sqlite3
from ..config import DATABASE_PATH
import hashlib

router = APIRouter(prefix="/api/auth", tags=["Auth"])

class SignupRequest(BaseModel):
    email: str
    password: str
    full_name: str
    role: str

class LoginRequest(BaseModel):
    email: str
    password: str

# Hash password helper
def hash_password(password: str):
    return hashlib.sha256(password.encode()).hexdigest()

@router.post("/signup")
async def signup(data: SignupRequest):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    hashed_pw = hash_password(data.password)
    try:
        cursor.execute(
            "INSERT INTO users (email, hashed_password, full_name, role) VALUES (?, ?, ?, ?)",
            (data.email, hashed_pw, data.full_name, data.role)
        )
        conn.commit()
        return {"message": "User registered successfully"}
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Email already exists")
    finally:
        conn.close()

@router.post("/login")
async def login(data: LoginRequest):
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    hashed_pw = hash_password(data.password)
    cursor.execute(
        "SELECT id, email, full_name, role FROM users WHERE email=? AND hashed_password=?",
        (data.email, hashed_pw)
    )
    user = cursor.fetchone()
    conn.close()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"id": user[0], "email": user[1], "full_name": user[2], "role": user[3]}
