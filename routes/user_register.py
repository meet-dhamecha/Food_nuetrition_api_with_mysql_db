from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from db import get_db
from utils.security import verify_api_key
from models.schemas import UserRegisterRequest, UserRegisterResponse
from services.user_registration_service import register_user_and_device

router = APIRouter(prefix="/user-register", tags=["User Register"], dependencies=[Depends(verify_api_key)])

@router.post("", response_model=UserRegisterResponse, summary="Register user and device")
def user_register(
    payload: UserRegisterRequest,
    db: Session = Depends(get_db),
):
    # Check if device_id already exists
    device_exists = db.execute(
        text("SELECT 1 FROM user WHERE device_id = :device_id LIMIT 1"),
        {"device_id": payload.device_id}
    ).first() is not None

    if device_exists:
        raise HTTPException(status_code=400, detail="User already exists")

    return register_user_and_device(db, payload)