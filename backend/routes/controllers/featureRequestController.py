from prisma import Prisma
from utils.errorHandler import AppError
from typing import Optional

prisma = Prisma()


# ==================== CREATE FEATURE REQUEST ====================
async def create_feature_request(
    title: str,
    description: str,
    product_name: str,
    company_name: str,
    demo_request_id: Optional[str] = None,
    priority: str = "MEDIUM",
) -> dict:
    """Create a new feature request"""
    
    # Validation
    if not all([title, description, product_name, company_name]):
        raise AppError("Missing required fields: title, description, productName, companyName", 400)
    
    valid_products = ["FastTrade99", "FastSales99", "FastHire99"]
    if product_name not in valid_products:
        raise AppError(f"Invalid product. Must be one of: {', '.join(valid_products)}", 400)
    
    # Validate demo_request_id if provided
    if demo_request_id:
        demo_exists = await prisma.demorequest.find_unique(where={"id": demo_request_id})
        if not demo_exists:
            raise AppError("Invalid demo request ID", 404)
    
    # Create feature request
    feature_request = await prisma.featurerequest.create(
        data={
            "title": title,
            "description": description,
            "product_name": product_name,
            "company_name": company_name,
            "demo_request_id": demo_request_id,
            "priority": priority,
            "status": "BACKLOG",
        },
        include={
            "demo_request": {
                "select": {"id": True, "product_name": True, "status": True},
            },
            "assigned_to": {
                "select": {"id": True, "name": True, "email": True},
            },
        },
    )
    
    return {
        "success": True,
        "message": "Feature request created successfully",
        "data": feature_request,
    }


# ==================== GET ALL FEATURE REQUESTS ====================
async def get_all_feature_requests(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    product_name: Optional[str] = None,
    assigned_to_id: Optional[str] = None,
    page: int = 1,
    limit: int = 10,
    user_id: Optional[str] = None,
    user_role: Optional[str] = None,
) -> dict:
    """Get all feature requests with filtering"""
    
    filter_dict = {}
    
    if status:
        filter_dict["status"] = status
    if priority:
        filter_dict["priority"] = priority
    if product_name:
        filter_dict["product_name"] = product_name
    if assigned_to_id:
        filter_dict["assigned_to_id"] = assigned_to_id
    
    # SALES/TECH can only see feature requests linked to their demos
    if user_role == "SALES":
        my_sales_demos = await prisma.demorequest.find_many(
            where={"sales_rep_id": user_id},
            select={"id": True},
        )
        demo_ids = [d.id for d in my_sales_demos]
        # Filter by demo IDs or company name
        filter_dict = {
            "OR": [
                {"demo_request_id": {"in": demo_ids}},
                {"company_name": {"not": None}},
            ],
            **{k: v for k, v in filter_dict.items() if k != "OR"},
        }
    elif user_role == "TECH":
        my_tech_demos = await prisma.demorequest.find_many(
            where={"tech_rep_id": user_id},
            select={"id": True},
        )
        demo_ids = [d.id for d in my_tech_demos]
        filter_dict["demo_request_id"] = {"in": demo_ids}
    
    skip = (page - 1) * limit
    
    feature_requests = await prisma.featurerequest.find_many(
        where=filter_dict,
        include={
            "demo_request": {
                "select": {"id": True, "product_name": True, "status": True, "contact_name": True},
            },
            "assigned_to": {
                "select": {"id": True, "name": True, "email": True},
            },
        },
        order_by={"created_at": "desc"},
        skip=skip,
        take=limit,
    )
    
    total = await prisma.featurerequest.count(where=filter_dict)
    
    return {
        "success": True,
        "message": "Feature requests retrieved successfully",
        "data": feature_requests,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit,
        },
    }


# ==================== GET SINGLE FEATURE REQUEST ====================
async def get_feature_request_by_id(feature_request_id: str) -> dict:
    """Get a single feature request"""
    
    feature_request = await prisma.featurerequest.find_unique(
        where={"id": feature_request_id},
        include={
            "demo_request": True,
            "assigned_to": {
                "select": {"id": True, "name": True, "email": True, "role": True},
            },
        },
    )
    
    if not feature_request:
        raise AppError("Feature request not found", 404)
    
    return {
        "success": True,
        "message": "Feature request retrieved successfully",
        "data": feature_request,
    }


# ==================== UPDATE FEATURE REQUEST ====================
async def update_feature_request(
    feature_request_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    assigned_to_id: Optional[str] = None,
    user_id: Optional[str] = None,
    user_role: Optional[str] = None,
) -> dict:
    """Update a feature request"""
    
    # Find feature request
    feature_request = await prisma.featurerequest.find_unique(
        where={"id": feature_request_id},
    )
    
    if not feature_request:
        raise AppError("Feature request not found", 404)
    
    # Check permissions
    if (user_role not in ["ADMIN", "MANAGEMENT"] and 
        feature_request.assigned_to_id != user_id):
        raise AppError("You do not have permission to update this feature request", 403)
    
    # Validate assigned_to_id if provided
    if assigned_to_id:
        user_exists = await prisma.user.find_unique(where={"id": assigned_to_id})
        if not user_exists:
            raise AppError("Invalid user ID", 404)
    
    update_data = {}
    if title:
        update_data["title"] = title
    if description:
        update_data["description"] = description
    if status:
        update_data["status"] = status
    if priority:
        update_data["priority"] = priority
    if assigned_to_id:
        update_data["assigned_to_id"] = assigned_to_id
    
    # If status is COMPLETED, set completed_at
    if status == "COMPLETED":
        from datetime import datetime
        update_data["completed_at"] = datetime.now()
    
    updated_feature_request = await prisma.featurerequest.update(
        where={"id": feature_request_id},
        data=update_data,
        include={
            "demo_request": {
                "select": {"id": True, "product_name": True, "status": True},
            },
            "assigned_to": {
                "select": {"id": True, "name": True, "email": True},
            },
        },
    )
    
    return {
        "success": True,
        "message": "Feature request updated successfully",
        "data": updated_feature_request,
    }


# ==================== ASSIGN FEATURE REQUEST ====================
async def assign_feature_request(
    feature_request_id: str,
    assigned_to_id: str,
) -> dict:
    """Assign feature request to a user"""
    
    if not assigned_to_id:
        raise AppError("assignedToId is required", 400)
    
    # Verify user exists
    user_exists = await prisma.user.find_unique(where={"id": assigned_to_id})
    if not user_exists:
        raise AppError("User not found", 404)
    
    # Find and update feature request
    feature_request = await prisma.featurerequest.find_unique(
        where={"id": feature_request_id},
    )
    
    if not feature_request:
        raise AppError("Feature request not found", 404)
    
    updated_feature_request = await prisma.featurerequest.update(
        where={"id": feature_request_id},
        data={
            "assigned_to_id": assigned_to_id,
            "status": "IN_PROGRESS",
        },
        include={
            "demo_request": {
                "select": {"id": True, "product_name": True},
            },
            "assigned_to": {
                "select": {"id": True, "name": True, "email": True},
            },
        },
    )
    
    return {
        "success": True,
        "message": "Feature request assigned successfully",
        "data": updated_feature_request,
    }


# ==================== DELETE FEATURE REQUEST ====================
async def delete_feature_request(feature_request_id: str) -> dict:
    """Delete a feature request"""
    
    # Find feature request
    feature_request = await prisma.featurerequest.find_unique(
        where={"id": feature_request_id},
    )
    
    if not feature_request:
        raise AppError("Feature request not found", 404)
    
    await prisma.featurerequest.delete(where={"id": feature_request_id})
    
    return {
        "success": True,
        "message": "Feature request deleted successfully",
    }


# ==================== GET FEATURE REQUESTS BY PRODUCT ====================
async def get_feature_requests_by_product(
    product_name: str,
    status: Optional[str] = None,
    page: int = 1,
    limit: int = 10,
) -> dict:
    """Get feature requests for a specific product"""
    
    valid_products = ["FastTrade99", "FastSales99", "FastHire99"]
    if product_name not in valid_products:
        raise AppError(f"Invalid product. Must be one of: {', '.join(valid_products)}", 400)
    
    filter_dict = {"product_name": product_name}
    if status:
        filter_dict["status"] = status
    
    skip = (page - 1) * limit
    
    feature_requests = await prisma.featurerequest.find_many(
        where=filter_dict,
        include={
            "assigned_to": {
                "select": {"id": True, "name": True, "email": True},
            },
        },
        order_by=[
            {"priority": "desc"},
            {"created_at": "desc"},
        ],
        skip=skip,
        take=limit,
    )
    
    total = await prisma.featurerequest.count(where=filter_dict)
    
    return {
        "success": True,
        "message": f"Feature requests for {product_name} retrieved successfully",
        "data": feature_requests,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit,
        },
    }
