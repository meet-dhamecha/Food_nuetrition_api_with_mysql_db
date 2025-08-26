from sqlalchemy import Column, Integer, String
from db import Base

class User(Base):
    __tablename__ = "user"

    # device_id is the PRIMARY KEY (per your schema)
    device_id = Column(String(100), primary_key=True, index=True)
    # integer id is UNIQUE (not PK)
    id = Column(Integer, unique=True)
    
