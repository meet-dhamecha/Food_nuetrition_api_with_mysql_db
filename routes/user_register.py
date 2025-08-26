from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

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
    return register_user_and_device(db, payload)
