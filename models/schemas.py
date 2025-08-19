from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


# ---------- Request DTOs ----------

class AnalyzeFoodResponseDTO(BaseModel):
    # What the client (Android) receives
    text: str
    data_json: Optional[Any] = None
    token_usage: dict

    # ...existing code...


# ---------- DB DTOs ----------

class FoodAnalysisDTO(BaseModel):
    id: int
    filename: str
    mime_type: str
    size_bytes: int
    sha256: str
    llm_text: str
    llm_json: Optional[Any] = None
    input_tokens: int
    output_tokens: int
    total_tokens: int
    created_at: datetime

    class Config:
        from_attributes = True