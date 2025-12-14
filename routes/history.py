from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from config.security import role_required, get_current_user
from config.db import get_db
from typing import Annotated
import models
from pydantic import BaseModel
from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/history",
    tags=["history"]
)

db_dependency = Annotated[Session, Depends(get_db)]

class HistoryRequest(BaseModel):
    result: str
    confidence: str
    start_timestamp: str
    end_timestamp: str
    output_video_url: str
    processing_time: str

@router.get("/", dependencies=[Depends(role_required(["admin"]))])
async def get_history(db: db_dependency):
    return db.query(models.History).all()

@router.get("/user")
async def get_history(db: db_dependency, current_user = Depends(get_current_user)):
    return db.query(models.History).filter(models.History.user_id == current_user.id).all()

@router.post("/")
async def create_history(history_request: HistoryRequest, db: db_dependency, current_user = Depends(get_current_user)):
    
    history_record = models.History(
        user_id=current_user.id,
        result=history_request.result,
        confidence=history_request.confidence,
        start_timestamp=history_request.start_timestamp,
        end_timestamp=history_request.end_timestamp,
        output_video_url=history_request.output_video_url,
        processing_time=history_request.processing_time,
    )

    db.add(history_record)
    db.commit()
    db.refresh(history_record)

    return JSONResponse(
        status_code=status.HTTP_201_CREATED, 
        content={
            "message": "history record added successfully",
            "user": history_record.to_dict()
        }
    )   