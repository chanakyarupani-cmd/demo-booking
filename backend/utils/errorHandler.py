from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from typing import Optional
import traceback
import os


class AppError(Exception):
    """Custom application error"""
    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


def catch_async_errors(func):
    """Decorator to catch async errors and pass them to error handler"""
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except AppError as e:
            raise e
        except Exception as e:
            raise AppError(str(e), 500)
    return wrapper


async def error_handler(request: Request, exc: Exception):
    """Global error handling middleware"""
    
    # Default values
    status_code = 500
    message = "Internal Server Error"
    
    # Handle custom AppError
    if isinstance(exc, AppError):
        status_code = exc.status_code
        message = exc.message
    
    # Handle HTTPException
    elif isinstance(exc, HTTPException):
        status_code = exc.status_code
        message = exc.detail
    
    # Handle Prisma validation errors
    elif hasattr(exc, 'code'):
        if exc.code == "P2002":
            status_code = 400
            message = f"Duplicate field value entered"
        elif exc.code == "P2025":
            status_code = 404
            message = "Resource not found"
        else:
            status_code = 400
            message = str(exc)
    
    # Handle JWT errors
    elif "token" in str(exc).lower() or "jwt" in str(exc).lower():
        status_code = 401
        message = "Invalid or expired token"
    
    # Generic error
    else:
        message = str(exc)
    
    response = {
        "success": False,
        "message": message,
    }
    
    # Add stack trace in development
    if os.getenv("ENVIRONMENT") == "development":
        response["stack"] = traceback.format_exc()
    
    return JSONResponse(
        status_code=status_code,
        content=response
    )
