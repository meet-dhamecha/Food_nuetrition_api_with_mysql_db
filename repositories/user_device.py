from sqlalchemy.orm import Session
from entities.user_device import UserDevice

def insert_user_device(
    db: Session,
    *,
    device_id: str,
    manufacturer: str | None,
    brand: str | None,
    model: str | None,
    device: str | None,
    product: str | None,
    sdk: int | None,
    release_version: str | None,
) -> UserDevice:
    rec = UserDevice(
        device_id=device_id,
        manufacturer=manufacturer,
        brand=brand,
        model=model,
        device=device,
        product=product,
        sdk=sdk,
        release_version=release_version,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec
