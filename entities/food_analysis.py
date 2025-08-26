import uuid
from sqlalchemy import Column, Integer, String, Text, DateTime, func  # works on MySQL 5.7+
from db import Base

class FoodAnalysis(Base):
    __tablename__ = "food_analyses"

    id = Column(Integer, primary_key=True, index=True)
    guid = Column(String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    device_id = Column(String(255), nullable=True)
    food_name = Column(String(255), nullable=True)
    actual_filename = Column(String(255), nullable=False)
    file_path = Column(String(255), nullable=False)  # Only the guid-based filename
    mime_type = Column(String(50), nullable=False)
    size_bytes = Column(Integer, nullable=False)
    llm_json = Column(Text, nullable=False)
    input_tokens = Column(Integer, nullable=False)
    output_tokens = Column(Integer, nullable=False)
    total_tokens = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())