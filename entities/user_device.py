from sqlalchemy import Column, Integer, String, ForeignKey
from db import Base


class UserDevice(Base):
    __tablename__ = "user_device"

    user_id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    device_id = Column(String(100), ForeignKey("user.device_id"), nullable=False, index=True)
    manufacturer = Column(String(100))
    brand = Column(String(100))
    model = Column(String(100))
    device = Column(String(100))
    product = Column(String(100))
    sdk = Column(Integer)
    release_version = Column(String(50))
