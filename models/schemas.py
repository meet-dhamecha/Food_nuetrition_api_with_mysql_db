from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime



# Request DTO for /user-register
class UserRegisterRequest(BaseModel):
    device_id: str = Field(..., max_length=100)
    manufacturer: Optional[str] = Field(None, max_length=100)
    brand: Optional[str] = Field(None, max_length=100)
    model: Optional[str] = Field(None, max_length=100)
    device: Optional[str] = Field(None, max_length=100)
    product: Optional[str] = Field(None, max_length=100)
    sdk: Optional[int] = None
    release_version: Optional[str] = Field(None, max_length=50)

# Response DTO
class UserRegisterResponse(BaseModel):
    device_id: str
    user_device_id: int
    created_user: bool  # True if we inserted a new row into `user`
    created_user_device: bool  # True if we inserted a new row into `user_device`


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