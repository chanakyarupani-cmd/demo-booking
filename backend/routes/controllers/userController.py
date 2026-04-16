import bcrypt
from prisma import Prisma
from fastapi import HTTPException
from utils.jwtUtils import generate_token
from utils.errorHandler import AppError
from typing import Optional
from datetime import datetime

prisma = Prisma()


# ==================== REGISTER ====================
async def register(name: str, email: str, password: str, role: str = "SALES", department: Optional[str] = None) -> dict:
    """Register a new user"""
    
    # Validation
    if not name or not email or not password:
        raise AppError("Missing required fields: name, email, password", 400)
    
    if len(password) < 6:
        raise AppError("Password must be at least 6 characters long", 400)
    
    valid_roles = ["ADMIN", "SALES", "TECH", "MANAGEMENT"]
    if role and role not in valid_roles:
        raise AppError(f"Invalid role. Must be one of: {', '.join(valid_roles)}", 400)
    
    # Check if user already exists
    existing_user = await prisma.user.find_unique(where={"email": email})
    if existing_user:
        raise AppError("Email already registered", 409)
    
    # Hash password
    hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt(10)).decode()
    
    # Create user
    user = await prisma.user.create(
        data={
            "name": name,
            "email": email,
            "password": hashed_password,
            "role": role,
            "department": department,
        }
    )
    
    # Generate token
    token = generate_token(user.id)
    
    # Remove password from response
    user_dict = user.__dict__.copy()
    del user_dict["password"]
    
    return {
        "success": True,
        "message": "User registered successfully",
        "data": {
            "user": user_dict,
            "token": token,
        },
    }


# ==================== LOGIN ====================
async def login(email: str, password: str) -> dict:
    """Login user"""
    
    # Validation
    if not email or not password:
        raise AppError("Email and password are required", 400)
    
    # Find user
    user = await prisma.user.find_unique(where={"email": email})
    if not user:
        raise AppError("Invalid email or password", 401)
    
    if not user.is_active:
        raise AppError("User account is inactive", 403)
    
    # Compare password
    is_password_valid = bcrypt.checkpw(password.encode(), user.password.encode())
    if not is_password_valid:
        raise AppError("Invalid email or password", 401)
    
    # Generate token
    token = generate_token(user.id)
    
    # Remove password from response
    user_dict = user.__dict__.copy()
    del user_dict["password"]
    
    return {
        "success": True,
        "message": "Login successful",
        "data": {
            "user": user_dict,
            "token": token,
        },
    }


# ==================== GET CURRENT USER ====================
async def get_current_user(user_id: str) -> dict:
    """Get current user profile"""
    
    user = await prisma.user.find_unique(
        where={"id": user_id},
        include={
            "demo_requests_as_sales": {
                "select": {"id": True, "product_name": True, "status": True},
                "take": 5,
            },
            "action_items": {
                "select": {"id": True, "title": True, "status": True, "priority": True},
                "take": 5,
            },
        },
    )
    
    if not user:
        raise AppError("User not found", 404)
    
    # Remove password
    user_dict = user.__dict__.copy()
    del user_dict["password"]
    
    return {
        "success": True,
        "message": "User retrieved successfully",
        "data": user_dict,
    }


# ==================== UPDATE USER PROFILE ====================
async def update_profile(user_id: str, name: Optional[str] = None, department: Optional[str] = None) -> dict:
    """Update user profile"""
    
    update_data = {}
    if name:
        update_data["name"] = name
    if department:
        update_data["department"] = department
    
    user = await prisma.user.update(
        where={"id": user_id},
        data=update_data,
    )
    
    user_dict = user.__dict__.copy()
    del user_dict["password"]
    
    return {
        "success": True,
        "message": "Profile updated successfully",
        "data": user_dict,
    }


# ==================== CHANGE PASSWORD ====================
async def change_password(user_id: str, current_password: str, new_password: str) -> dict:
    """Change user password"""
    
    if not current_password or not new_password:
        raise AppError("Current password and new password are required", 400)
    
    if len(new_password) < 6:
        raise AppError("New password must be at least 6 characters long", 400)
    
    # Get user with password
    user = await prisma.user.find_unique(where={"id": user_id})
    
    # Verify current password
    is_password_valid = bcrypt.checkpw(current_password.encode(), user.password.encode())
    if not is_password_valid:
        raise AppError("Current password is incorrect", 401)
    
    # Hash new password
    hashed_new_password = bcrypt.hashpw(new_password.encode(), bcrypt.gensalt(10)).decode()
    
    # Update password
    await prisma.user.update(
        where={"id": user_id},
        data={"password": hashed_new_password},
    )
    
    return {
        "success": True,
        "message": "Password changed successfully",
    }


# ==================== GET ALL USERS (ADMIN ONLY) ====================
async def get_all_users(role: Optional[str] = None, is_active: Optional[bool] = None, page: int = 1, limit: int = 10) -> dict:
    """Get all users (admin only)"""
    
    filter_dict = {}
    if role:
        filter_dict["role"] = role
    if is_active is not None:
        filter_dict["is_active"] = is_active
    
    skip = (page - 1) * limit
    
    users = await prisma.user.find_many(
        where=filter_dict,
        skip=skip,
        take=limit,
        order_by={"created_at": "desc"},
    )
    
    total = await prisma.user.count(where=filter_dict)
    
    # Remove passwords
    users_list = []
    for user in users:
        user_dict = user.__dict__.copy()
        del user_dict["password"]
        users_list.append(user_dict)
    
    return {
        "success": True,
        "message": "Users retrieved successfully",
        "data": users_list,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit,
        },
    }


# ==================== UPDATE USER (ADMIN ONLY) ====================
async def update_user(user_id: str, name: Optional[str] = None, role: Optional[str] = None, department: Optional[str] = None, is_active: Optional[bool] = None) -> dict:
    """Update user (admin only)"""
    
    # Find user
    user_exists = await prisma.user.find_unique(where={"id": user_id})
    if not user_exists:
        raise AppError("User not found", 404)
    
    update_data = {}
    if name:
        update_data["name"] = name
    if role:
        update_data["role"] = role
    if department:
        update_data["department"] = department
    if is_active is not None:
        update_data["is_active"] = is_active
    
    updated_user = await prisma.user.update(
        where={"id": user_id},
        data=update_data,
    )
    
    user_dict = updated_user.__dict__.copy()
    del user_dict["password"]
    
    return {
        "success": True,
        "message": "User updated successfully",
        "data": user_dict,
    }


# ==================== DELETE USER (ADMIN ONLY) ====================
async def delete_user(current_user_id: str, user_id_to_delete: str) -> dict:
    """Delete/deactivate user (admin only)"""
    
    # Prevent self-deletion
    if user_id_to_delete == current_user_id:
        raise AppError("You cannot delete your own account", 400)
    
    # Find and deactivate user
    user = await prisma.user.find_unique(where={"id": user_id_to_delete})
    if not user:
        raise AppError("User not found", 404)
    
    # Soft delete - set is_active to false
    await prisma.user.update(
        where={"id": user_id_to_delete},
        data={"is_active": False},
    )
    
    return {
        "success": True,
        "message": "User deactivated successfully",
    }
