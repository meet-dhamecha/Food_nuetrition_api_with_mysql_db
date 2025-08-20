import base64
import json
import httpx
from typing import Any, Dict, Tuple

from config import GEMINI_API_KEY, GEMINI_API_URL

HTTPX_TIMEOUT = httpx.Timeout(connect=10.0, read=120.0, write=30.0, pool=60.0)

PROMPT = (
    "Food recognition & nutrition expert. Detect all dishes in image. "
    "For each dish: name (string), count (int), nutrition {calories, protein_g, carbs_g, fat_g, "
    "fiber_g, sugar_g, sodium_mg, cholesterol_mg} numbers only (kcal/g/mg implied), "
    "best_meal_time (breakfast|lunch|dinner|snack). Unknown=0. Round to 1 decimal. "
    "Output ONLY JSON: "
    '{"dishes":[{"name":"","count":0,"nutrition":{"calories":0,"protein_g":0,"carbs_g":0,'
    '"fat_g":0,"fiber_g":0,"sugar_g":0,"sodium_mg":0,"cholesterol_mg":0},"best_meal_time":""}]}'
)

def _b64(data: bytes) -> str:   
    return base64.b64encode(data).decode("utf-8")

def _extract_text(resp: Dict[str, Any]) -> str:
    candidates = resp.get("candidates") or []
    if candidates:
        content = candidates[0].get("content") or {}
        parts = content.get("parts") or []
        chunks = [p.get("text") for p in parts if isinstance(p, dict) and "text" in p]
        if chunks:
            return "\n".join(chunks)

    contents = resp.get("contents") or []
    if contents and isinstance(contents, list):
        parts = contents[0].get("parts") or []
        if parts and isinstance(parts, list):
            first = parts[0]
            if isinstance(first, dict) and "text" in first:
                return first["text"]
    return ""

def _extract_usage(resp: Dict[str, Any]) -> Tuple[int, int, int]:
    meta = resp.get("usageMetadata", {}) or {}
    return (
        int(meta.get("promptTokenCount", 0)),
        int(meta.get("candidatesTokenCount", 0)),
        int(meta.get("totalTokenCount", 0)),
    )

async def call_gemini_with_image(image_bytes: bytes, mime_type: str, food_name: str = None) -> Dict[str, Any]:
    # Add food_name to the prompt only if provided and not empty
    if food_name and food_name.strip():
        prompt = (
        f"User hint: The food or dish in the image is likely '{food_name.strip()}'. "
        "Use this information to improve your recognition and nutrition analysis.\n"
        + PROMPT
    )
    else:
        prompt = PROMPT

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt},
                    {"inline_data": {"mime_type": mime_type, "data": _b64(image_bytes)}},
                ]
            }
        ]
    }
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": GEMINI_API_KEY,
    }

    async with httpx.AsyncClient(timeout=HTTPX_TIMEOUT) as client:
        resp = await client.post(GEMINI_API_URL, headers=headers, json=payload)

    if resp.status_code != 200:
        # bubble up the raw error details
        try:
            detail = resp.json()
        except Exception:
            detail = resp.text
        raise RuntimeError(f"Gemini error: {resp.status_code} - {detail}")

    return resp.json()

def parse_gemini(resp: Dict[str, Any]) -> Tuple[str, dict, dict]:
    """
    Returns: (json_obj_or_none, token_usage_dict)
    """
    text = _extract_text(resp)
    json_obj = None
    if text:
        cleaned = text.strip()
        # Remove code block markers if present
        if cleaned.startswith("```json"):
            cleaned = cleaned[len("```json"):].strip()
        if cleaned.startswith("```"):
            cleaned = cleaned[len("```"):].strip()
        if cleaned.endswith("```"):
            cleaned = cleaned[:-len("```")].strip()
        try:
            json_obj = json.loads(cleaned)
        except json.JSONDecodeError:
            json_obj = None  # not valid JSON; keep text as-is

    in_t, out_t, tot_t = _extract_usage(resp)
    usage = {"input_tokens": in_t, "output_tokens": out_t, "total_tokens": tot_t}
    return json_obj, usage
