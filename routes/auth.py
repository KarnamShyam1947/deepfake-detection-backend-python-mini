from datetime import timedelta
from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from config.db import SessionLocal
from config.security import get_current_user, verify_password, hash_password, create_access_token
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from sqlalchemy.orm import Session
import models

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)

class LoginRequest(BaseModel):
    email: str
    password: str
    
class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    
class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    
class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    
def get_db():
    db = SessionLocal()
    try: 
        yield db

    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
    
@router.post("/register")
async def register_user(auth: RegisterRequest, db: db_dependency):
    exists = db.query(models.User).filter(models.User.email == auth.email).first()
    
    if exists:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT, 
            content={"error": "Email already registered"}
        )
        
    db_user = models.User(
        name=auth.name, 
        email=auth.email, 
        password=hash_password(auth.password)
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return JSONResponse(
        status_code=status.HTTP_201_CREATED, 
        content={
            "message": "User registered successfully",
            "user": db_user.to_dict()
        }
    )   

@router.post("/login")
async def login_user(auth: LoginRequest, db: db_dependency):
    exists = db.query(models.User).filter(models.User.email == auth.email).first()
    
    if not exists:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, 
            content={"error": "Invalid email or password"}
        )
        
    if not verify_password(auth.password, exists.password):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST, 
            content={"error": "Invalid email or password"}
        )
        
    return JSONResponse(
        status_code=status.HTTP_200_OK, 
        content={
            "message": "Login successful",
            "user": exists.to_dict()
        }
    )

@router.post("/token", response_model=TokenResponse)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db=Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")

    access_token = create_access_token(
        data={"sub": user.email, "role": user.role, "user": user.to_dict()},
        expires_delta=timedelta(minutes=10)
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/me", response_model=UserResponse)
def read_current_user(current_user: models.User = Depends(get_current_user)):
    return current_user.to_dict()
