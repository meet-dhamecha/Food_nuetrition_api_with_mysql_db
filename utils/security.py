from fastapi import Header, HTTPException

# Your secret API key
API_KEY = "super_secret_1234!$@#_teampoine_2025"

def verify_api_key(x_api_key: str = Header(..., alias="x-api-key")) -> bool:
    """
    Verify the API key passed in the 'x-api-key' header.
    """
    if x_api_key != API_KEY:
        raise HTTPException(status_code=403, detail="Invalid API key")
    return True
