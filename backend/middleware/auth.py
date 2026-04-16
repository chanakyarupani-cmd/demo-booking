from fastapi import Depends, HTTPException, Request
from utils.jwtUtils import verify_token, get_token_from_request
from prisma import Prisma
from typing import Optional, List

prisma = Prisma()


async def authenticate(request: Request) -> dict:
    """
    Middleware to verify JWT and attach user to request
    """
    auth_header = request.headers.get("Authorization")
    token = get_token_from_request(auth_header)
    
    if not token:
        raise HTTPException(status_code=401, detail="No authentication token provided")
    
    try:
        decoded = verify_token(token)
        user = await prisma.user.find_unique(where={"id": decoded["id"]})
        
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="User not found or inactive")
        
        return user
    except Exception as e:
        raise HTTPException(status_code=401, detail="Authentication failed")


def authorize(*allowed_roles: str):
    """
    Middleware to check if user has required role
    """
    async def check_role(user: dict = Depends(authenticate)):
        if user.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access denied. Required role: {' or '.join(allowed_roles)}"
            )
        return user
    return check_role


async def verify_ownership_or_admin(user: dict, resource_user_id: str) -> bool:
    """
    Verify resource ownership or admin status
    """
    if user.get("role") == "ADMIN":
        return True
    
    if user.get("id") == resource_user_id:
        return True
    
    raise HTTPException(status_code=403, detail="You do not have permission for this resource")
