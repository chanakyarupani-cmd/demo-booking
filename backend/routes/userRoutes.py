from fastapi import APIRouter, Depends, Query
from controllers import userController
from middleware.auth import authenticate, authorize
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/users", tags=["users"])


# ==================== REQUEST MODELS ====================
class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    role: Optional[str] = "SALES"
    department: Optional[str] = None


class LoginRequest(BaseModel):
    email: str
    password: str


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    department: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


class UpdateUserRequest(BaseModel):
    name: Optional[str] = None
    role: Optional[str] = None
    department: Optional[str] = None
    is_active: Optional[bool] = None


# ==================== PUBLIC ROUTES ====================

@router.post("/register")
async def register(request: RegisterRequest):
    """Register a new user"""
    return await userController.register(
        request.name,
        request.email,
        request.password,
        request.role,
        request.department,
    )


@router.post("/login")
async def login(request: LoginRequest):
    """Login user"""
    return await userController.login(request.email, request.password)


# ==================== AUTHENTICATED ROUTES ====================

@router.get("/me")
async def get_me(user: dict = Depends(authenticate)):
    """Get current user profile"""
    return await userController.get_current_user(user["id"])


@router.patch("/me")
async def update_me(request: UpdateProfileRequest, user: dict = Depends(authenticate)):
    """Update own profile"""
    return await userController.update_profile(user["id"], request.name, request.department)


@router.patch("/me/change-password")
async def change_pwd(request: ChangePasswordRequest, user: dict = Depends(authenticate)):
    """Change password"""
    return await userController.change_password(
        user["id"],
        request.current_password,
        request.new_password,
    )


# ==================== ADMIN ONLY ROUTES ====================

@router.get("/")
async def get_all_users(
    role: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    page: int = Query(1),
    limit: int = Query(10),
    user: dict = Depends(authorize("ADMIN")),
):
    """Get all users (admin only)"""
    return await userController.get_all_users(role, is_active, page, limit)


@router.patch("/{user_id}")
async def update_user(
    user_id: str,
    request: UpdateUserRequest,
    current_user: dict = Depends(authorize("ADMIN")),
):
    """Update user (admin only)"""
    return await userController.update_user(
        user_id,
        request.name,
        request.role,
        request.department,
        request.is_active,
    )


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    current_user: dict = Depends(authorize("ADMIN")),
):
    """Delete/deactivate user (admin only)"""
    return await userController.delete_user(current_user["id"], user_id)
