from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, auth
from pydantic import BaseModel, EmailStr, Field, validator
import re

router = APIRouter()

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8)

    @validator("email")
    def gmail_lowercase(cls, v):
        v_lower = v.lower()
        if not v_lower.endswith("@gmail.com"):
            raise ValueError("Email must be a gmail.com address")
        return v_lower

    @validator("password")
    def strong_password(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must contain an uppercase letter")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must contain a lowercase letter")
        if not re.search(r"[0-9]", v):
            raise ValueError("Password must contain a number")
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", v):
            raise ValueError("Password must contain a special character")
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

    @validator("email")
    def gmail_lowercase(cls, v):
        return v.lower()

@router.post("/register")
def register(user: UserRegister, db: Session = Depends(get_db)):
    existing = crud.get_user_by_email(db, user.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")
    new_user = crud.create_user(db, user.name, user.email, user.password)
    return {"message": "User registered successfully"}

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, user.email)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    if not auth.verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid password")
    token = auth.create_access_token({"sub": db_user.email})
    return {"message": "Login successful", "access_token": token, "token_type": "bearer"}

@router.post("/logout")
def logout():
    return {"message": "User logged out successfully"}