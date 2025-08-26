from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, Form, Request, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from datetime import date

import uuid
from config import UPLOADS_DIR
import os
import json

from db import get_db
from models.schemas import AnalyzeFoodResponseDTO
from repositories.food_repo import save_food_analysis
from services.gemini_service import call_gemini_with_image, parse_gemini
from utils.resize_image import resize_image
from utils.security import verify_api_key

router = APIRouter(tags=["Analyze"], dependencies=[Depends(verify_api_key)])

@router.get(
    "/analyze-food",
    summary="Get food analysis records for a device (paginated, date range)",
)

def get_food_analysis(
    device_id: str = Query(..., description="Device ID"),
    page: int = Query(1, ge=1, description="Page number"),
    start_date: date = Query(..., description="Start date (YYYY-MM-DD)"),
    end_date: date = Query(None, description="End date (YYYY-MM-DD)"),
    db: Session = Depends(get_db),
    request: Request = None,
):
    if not device_id or not device_id.strip():
        raise HTTPException(status_code=400, detail="device_id is required")

    device_exists = db.execute(
        text("SELECT 1 FROM user WHERE device_id = :device_id LIMIT 1"),
        {"device_id": device_id}
    ).first() is not None
    if not device_exists:
        raise HTTPException(status_code=404, detail="User does not exist")

    page_size = 10
    offset = (page - 1) * page_size

    # Build date filter
    date_filter = ""
    params = {"device_id": device_id, "limit": page_size, "offset": offset}
    if start_date:
        date_filter += " AND created_at >= :start_date"
        params["start_date"] = start_date
    if end_date:
        date_filter += " AND created_at <= :end_date"
        params["end_date"] = end_date

    query = f"""
        SELECT file_path, llm_json, created_at
        FROM food_analyses
        WHERE device_id = :device_id
        {date_filter}
        ORDER BY created_at DESC
        LIMIT :limit OFFSET :offset
    """

    records = db.execute(text(query), params).fetchall()

    base_url = str(request.base_url).rstrip("/")
    image_url_prefix = f"{base_url}/uploads"

    result = []
    for row in records:
        file_path, llm_json, created_at = row
        image_url = f"{image_url_prefix}/{file_path}"

        try:
            llm_json_obj = json.loads(llm_json) if llm_json else None
        except Exception:
            llm_json_obj = llm_json  # Fallback to raw string if parsing fails
        result.append({
            "image_url": image_url,
            "llm_json": llm_json_obj,
            "created_at": created_at,
        })

    return {
        "page": page,
        "page_size": page_size,
        "records": result
    }
    
@router.post(
    "/analyze-food",
    response_model=AnalyzeFoodResponseDTO,
    summary="Analyze food image and return dish name + nutrition (text/JSON)"
)
async def analyze_food(
    file: UploadFile = File(...),
    food_name: str = Form(""),
    device_id: str = Form(None),
    db: Session = Depends(get_db),
):
    # Validate file
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload a valid image file")

    if not device_id or not device_id.strip() or device_id.strip() == "string":
        raise HTTPException(status_code=400, detail="device_id is required")
    
    # Resize image before reading bytes
    resized_image_buf = resize_image(file)
    if resized_image_buf is None:
        raise HTTPException(status_code=400, detail="Image resizing failed")
    image_bytes = resized_image_buf.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Empty file uploaded")

    # Generate GUID and filenames
    guid = str(uuid.uuid4())
    original_filename = file.filename
    ext = os.path.splitext(original_filename)[1] or '.png'
    guid_filename = f"{guid}{ext}"

    # Ensure uploads folder exists
    os.makedirs(UPLOADS_DIR, exist_ok=True)

    # Save the file with the GUID filename
    guid_file_path = os.path.join(UPLOADS_DIR, guid_filename)
    with open(guid_file_path, "wb") as f:
        f.write(image_bytes)

    # Add food_name to prompt if provided
    gemini_prompt_kwargs = {}
    if food_name and food_name.strip():
        gemini_prompt_kwargs['food_name'] = food_name.strip()

    # Call Gemini service
    try:
        gemini_raw = await call_gemini_with_image(image_bytes, file.content_type, **gemini_prompt_kwargs)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))

    device_exists = False
    if device_id:
        device_exists = db.execute(
            text("SELECT 1 FROM user WHERE device_id = :device_id LIMIT 1"),
            {"device_id": device_id}
        ).first() is not None
    if not device_exists:
            raise HTTPException(status_code=404, detail="User does not exist")
        
    # Parse Gemini response
    json_obj, usage = parse_gemini(gemini_raw)
    if not json_obj:
        raise HTTPException(status_code=502, detail="No valid JSON returned by Gemini")

    # Persist to DB
    food_name_db = food_name.strip() if food_name and food_name.strip() else None
    rec = save_food_analysis(
        db,
        guid=guid,
        device_id = device_id if device_exists else None,
        food_name=food_name_db,
        actual_filename=original_filename,
        file_path=guid_filename,  # Only the GUID filename
        mime_type=file.content_type,
        size_bytes=len(image_bytes),
        llm_json=json.dumps(json_obj),  # Store JSON as string
        input_tokens=usage["input_tokens"],
        output_tokens=usage["output_tokens"],
        total_tokens=usage["total_tokens"],
    )

    # Return only the JSON data (no token_usage) in the response
    return JSONResponse(
        content={
            "text": "",
            "data_json": json_obj
        },
        headers={"X-Record-Id": str(rec.id)}  # Optional: record ID in header
    )