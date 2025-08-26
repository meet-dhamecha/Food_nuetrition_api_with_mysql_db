from sqlalchemy.orm import Session
from typing import Optional, Any
from entities.food_analysis import FoodAnalysis
from models.schemas import FoodAnalysisDTO

def save_food_analysis(
    db: Session,
    guid: str,
    actual_filename: str,
    file_path: str,
    mime_type: str,
    size_bytes: int,
    llm_json: Optional[Any] = None,
    food_name: str = None,
    device_id: str = None,
    input_tokens: int = 0,
    output_tokens: int = 0,
    total_tokens: int = 0,
) -> FoodAnalysisDTO:
    rec = FoodAnalysis(
        guid = guid,
        device_id = device_id,
        food_name = food_name,
        actual_filename = actual_filename,
        file_path = file_path,
        mime_type = mime_type,
        size_bytes = size_bytes,
        llm_json = llm_json,
        input_tokens = input_tokens,
        output_tokens = output_tokens,
        total_tokens = total_tokens,
    )
    
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return rec

def get_food_analysis_by_id(db: Session, record_id: int) -> Optional[FoodAnalysisDTO]:
    return db.query(FoodAnalysis).filter(FoodAnalysis.id == record_id).first()

def list_food_analyses(db: Session, limit: int = 50, offset: int = 0):
    return (
        db.query(FoodAnalysis)
        .order_by(FoodAnalysis.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )