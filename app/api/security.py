import secrets

from fastapi import Header, HTTPException, status

from app.config import API_KEY


def verify_api_key(x_api_key: str = Header(default="")):
    if not API_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Server API authentication is not configured",
        )

    if not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key"
        )

    return True
