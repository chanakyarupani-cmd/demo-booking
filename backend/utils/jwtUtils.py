import jwt
import os
from datetime import datetime, timedelta
from fastapi import HTTPException

JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
JWT_EXPIRE = os.getenv("JWT_EXPIRE", "7d")


def generate_token(user_id: str) -> str:
    """Generate JWT token"""
    # Parse expiration time
    expire_time = 7  # default 7 days
    exp_str = JWT_EXPIRE
    
    if exp_str.endswith("d"):
        expire_time = int(exp_str[:-1])
    elif exp_str.endswith("h"):
        expire_time = int(exp_str[:-1]) / 24
    elif exp_str.endswith("m"):
        expire_time = int(exp_str[:-1]) / (24 * 60)
    
    expire = datetime.utcnow() + timedelta(days=expire_time)
    
    payload = {
        "id": user_id,
        "exp": expire,
        "iat": datetime.utcnow()
    }
    
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return token


def verify_token(token: str) -> dict:
    """Verify JWT token"""
    try:
        decoded = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return decoded
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired. Please login again.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token. Please login again.")


def get_token_from_request(auth_header: str) -> str:
    """Extract token from authorization header"""
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    return auth_header[7:]  # Remove "Bearer " prefix
