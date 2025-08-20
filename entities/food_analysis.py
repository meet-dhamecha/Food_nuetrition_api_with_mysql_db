import uuid
from sqlalchemy import Column, Integer, String, Text, DateTime, func, BigInteger
from sqlalchemy.dialects.mysql import JSON as MYSQL_JSON  # works on MySQL 5.7+
from db import Base

class FoodAnalysis(Base):
    
    __tablename__ = "food_analyses"
     
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    #Input metadata
    guid = Column(String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    filename = Column(String(255), nullable=False)
    file_path = Column(String(512), nullable=False)  # path to saved image
    mime_type = Column(String(100), nullable=False)
    size_bytes = Column(BigInteger, nullable=False)
    # Raw / parsed outputs
    llm_json = Column(MYSQL_JSON, nullable=True)        # parsed JSON if valid (nullable)
    
    # Token usage (optional)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    
    created_at = Column(DateTime, server_default=func.now(), index=True)