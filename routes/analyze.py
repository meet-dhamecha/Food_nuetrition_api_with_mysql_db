from fastapi import APIRouter, Depends, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from db import get_db
from utils.security import verify_api_key
from utils.hashing import sha256_bytes
from models.schemas import AnalyzeFoodResponseDTO
from repositories.food_repo import save_food_analysis
from services.gemini_service import call_gemini_with_image, parse_gemini
from utils.resize_image import resize_image

router = APIRouter()

@router.post(
    "/analyze-food",
    response_model=AnalyzeFoodResponseDTO,
    summary="Analyze food image and return dish name + nutrition (text/JSON)"
)
async def analyze_food(
    file: UploadFile = File(...),
    _: bool = Depends(verify_api_key),  # ✅ Enforce API key via x-api-key header
    db: Session = Depends(get_db),
):
    # Validate file
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload a valid image file")

    # Resize image before reading bytes
    resized_image_buf = resize_image(file)
    image_bytes = resized_image_buf.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty file uploaded")

    # Call Gemini service
    try:
        gemini_raw = await call_gemini_with_image(image_bytes, file.content_type)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))

    # Parse Gemini response
    json_obj, usage = parse_gemini(gemini_raw)
    if not json_obj:
        raise HTTPException(status_code=502, detail="No valid JSON returned by Gemini")

    # Persist to DB
    rec = save_food_analysis(
        db,
        filename=file.filename or "upload",
        mime_type=file.content_type,
        size_bytes=len(image_bytes),
        llm_json=json_obj,
        input_tokens=usage["input_tokens"],
        output_tokens=usage["output_tokens"],
        total_tokens=usage["total_tokens"],
    )

    # Prepare response DTO
    dto = AnalyzeFoodResponseDTO(
        text="",
        data_json=json_obj,
        token_usage=usage
    )

    return JSONResponse(
        content=dto.dict(),
        headers={"X-Record-Id": str(rec.id)}  # Optional: record ID in header
    )
