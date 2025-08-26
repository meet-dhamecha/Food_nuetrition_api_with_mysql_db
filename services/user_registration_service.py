from sqlalchemy.orm import Session
from models.schemas import UserRegisterRequest, UserRegisterResponse
from repositories.user_repo import ensure_user
from repositories.user_device import insert_user_device

def register_user_and_device(db: Session, payload: UserRegisterRequest) -> UserRegisterResponse:
    _, created_user = ensure_user(db, payload.device_id)

    dev = insert_user_device(
        db,
        device_id=payload.device_id,
        manufacturer=payload.manufacturer,
        brand=payload.brand,
        model=payload.model,
        device=payload.device,
        product=payload.product,
        sdk=payload.sdk,
        release_version=payload.release_version,
    )

    return UserRegisterResponse(
        device_id=payload.device_id,
        user_device_id=dev.user_id,
        created_user=created_user,
        created_user_device=True,
    )
