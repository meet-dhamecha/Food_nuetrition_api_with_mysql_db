from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from entities.user import User

def get_user_by_device_id(db: Session, device_id: str) -> User | None:
    return db.query(User).filter(User.device_id == device_id).first()

def ensure_user(db: Session, device_id: str) -> tuple[User, bool]:
    """
    Returns (user, created_flag). Inserts into `user` if not present.
    """
    user = get_user_by_device_id(db, device_id)
    if user:
        return user, False

    user = User(device_id=device_id)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        # Another request might have inserted it concurrently; fetch again
        user = get_user_by_device_id(db, device_id)
        if not user:
            raise
        return user, False

    db.refresh(user)
    return user, True
