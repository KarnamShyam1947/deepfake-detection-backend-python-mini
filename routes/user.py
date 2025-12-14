from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Annotated
import models
from config.db import get_db
from config.security import role_required
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/users",
    tags=["users"],
)

class UserBase(BaseModel):
    name: str
    email: str
    password: str

db_dependency = Annotated[Session, Depends(get_db)]


# @router.post("/", response_model=UserBase, status_code=status.HTTP_201_CREATED, dependencies=[Depends(role_required(["admin"]))])
# async def create_user(user: UserBase, db: db_dependency):
#     exists = db.query(models.User).filter(models.User.email == user.email).first()
    
#     if exists:
#         raise HTTPException(status_code=400, detail="Email already registered")
    
#     db_user = models.User(name=user.name, email=user.email, password=user.password)
#     db.add(db_user)
#     db.commit()
#     db.refresh(db_user)
#     return JSONResponse(
#         status_code=status.HTTP_201_CREATED, 
#         content={
#             "message": "User created successfully", 
#             "user": db_user
#         }
#     )

@router.get("/{user_id}", response_model=UserBase)
async def read_user(user_id: int, db: db_dependency):
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@router.get("/", dependencies=[Depends(role_required(["admin"]))])
async def read_users(db: db_dependency):
    users = db.query(models.User).all()
    return users