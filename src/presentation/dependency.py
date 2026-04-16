from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader
import os 



api_key_header = APIKeyHeader(name="X-API-Key", auto_error=True)

API_KEY = str(os.getenv("API_KEY"))

async def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    if api_key != API_KEY: 
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "invalid_api_key", "message": "Invalid or missing API key."},
        )
    return api_key