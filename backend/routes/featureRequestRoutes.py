from fastapi import APIRouter, Depends, Query
from controllers import featureRequestController
from middleware.auth import authenticate, authorize
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/feature-requests", tags=["feature-requests"])


# ==================== REQUEST MODELS ====================
class CreateFeatureRequestRequest(BaseModel):
    title: str
    description: str
    product_name: str
    company_name: str
    demo_request_id: Optional[str] = None
    priority: Optional[str] = "MEDIUM"


class UpdateFeatureRequestRequest(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    assigned_to_id: Optional[str] = None


class AssignFeatureRequestRequest(BaseModel):
    assigned_to_id: str


# ==================== FEATURE REQUEST ROUTES ====================

@router.post("/")
async def create_feature_request(
    request: CreateFeatureRequestRequest,
    user: dict = Depends(authorize("SALES", "TECH", "ADMIN", "MANAGEMENT")),
):
    """Create a new feature request"""
    return await featureRequestController.create_feature_request(
        request.title,
        request.description,
        request.product_name,
        request.company_name,
        request.demo_request_id,
        request.priority,
    )


@router.get("/")
async def get_feature_requests(
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    product_name: Optional[str] = Query(None),
    assigned_to_id: Optional[str] = Query(None),
    page: int = Query(1),
    limit: int = Query(10),
    user: dict = Depends(authenticate),
):
    """Get all feature requests"""
    return await featureRequestController.get_all_feature_requests(
        status,
        priority,
        product_name,
        assigned_to_id,
        page,
        limit,
        user["id"],
        user["role"],
    )


@router.get("/product/{product_name}")
async def get_by_product(
    product_name: str,
    status: Optional[str] = Query(None),
    page: int = Query(1),
    limit: int = Query(10),
    user: dict = Depends(authenticate),
):
    """Get feature requests by product"""
    return await featureRequestController.get_feature_requests_by_product(
        product_name,
        status,
        page,
        limit,
    )


@router.get("/{feature_request_id}")
async def get_feature_request(
    feature_request_id: str,
    user: dict = Depends(authenticate),
):
    """Get a single feature request"""
    return await featureRequestController.get_feature_request_by_id(feature_request_id)


@router.patch("/{feature_request_id}")
async def update_feature_request(
    feature_request_id: str,
    request: UpdateFeatureRequestRequest,
    user: dict = Depends(authenticate),
):
    """Update a feature request"""
    return await featureRequestController.update_feature_request(
        feature_request_id,
        request.title,
        request.description,
        request.status,
        request.priority,
        request.assigned_to_id,
        user["id"],
        user["role"],
    )


@router.patch("/{feature_request_id}/assign")
async def assign_feature_request(
    feature_request_id: str,
    request: AssignFeatureRequestRequest,
    user: dict = Depends(authorize("ADMIN", "MANAGEMENT")),
):
    """Assign a feature request to a user"""
    return await featureRequestController.assign_feature_request(
        feature_request_id,
        request.assigned_to_id,
    )


@router.delete("/{feature_request_id}")
async def delete_feature_request(
    feature_request_id: str,
    user: dict = Depends(authorize("ADMIN", "MANAGEMENT")),
):
    """Delete a feature request"""
    return await featureRequestController.delete_feature_request(feature_request_id)
