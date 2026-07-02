import jwt
import time
from typing import Optional, Dict
from fastapi import HTTPException, Security, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from backend.app.core.production_config import prod_settings
from backend.app.core.logger import logger

security_scheme = HTTPBearer(auto_error=False)

class AuthService:
    """
    Module 3: JWT Authentication & Authorization.
    Why it exists: Production APIs must verify identity and enforce access control.
    """

    @staticmethod
    def create_token(user_id: str, role: str = "user") -> str:
        payload = {
            "sub": user_id,
            "role": role,
            "iat": int(time.time()),
            "exp": int(time.time()) + prod_settings.JWT_EXPIRY_MINUTES * 60,
        }
        return jwt.encode(payload, prod_settings.JWT_SECRET_KEY, algorithm=prod_settings.JWT_ALGORITHM)

    @staticmethod
    def decode_token(token: str) -> Dict:
        try:
            return jwt.decode(token, prod_settings.JWT_SECRET_KEY, algorithms=[prod_settings.JWT_ALGORITHM])
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Token expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")

async def get_current_user(credentials: Optional[HTTPAuthorizationCredentials] = Security(security_scheme)) -> Dict:
    """Dependency injection function for protected routes."""
    if credentials is None:
        # Allow unauthenticated access in development
        return {"sub": "anonymous", "role": "guest"}
    return AuthService.decode_token(credentials.credentials)
