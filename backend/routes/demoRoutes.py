from fastapi import APIRouter, Depends, Query
from controllers import demoController
from middleware.auth import authenticate, authorize
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

router = APIRouter(prefix="/demos", tags=["demos"])


# ==================== REQUEST MODELS ====================
class CreateDemoRequest(BaseModel):
    product_name: str
    company_name: str
    contact_name: str
    contact_email: str
    contact_phone: Optional[str] = None
    preferred_datetime: datetime
    demo_type: Optional[str] = "STANDARD"


class UpdateStatusRequest(BaseModel):
    status: str


class ActionItemInput(BaseModel):
    title: str
    description: Optional[str] = None
    owner_id: Optional[str] = None
    priority: Optional[str] = "MEDIUM"
    deadline: Optional[datetime] = None


class AddNotesRequest(BaseModel):
    pain_points: Optional[str] = None
    budget_signals: Optional[str] = None
    timeline: Optional[str] = None
    general_notes: Optional[str] = None
    action_items: Optional[List[ActionItemInput]] = None


class UpdateActionItemRequest(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    deadline: Optional[datetime] = None


# ==================== DEMO REQUEST ROUTES ====================

@router.post("/")
async def create_demo(
    request: CreateDemoRequest,
    user: dict = Depends(authorize("SALES", "TECH", "ADMIN", "MANAGEMENT")),
):
    """Create a new demo request"""
    return await demoController.create_demo_request(
        request.product_name,
        request.company_name,
        request.contact_name,
        request.contact_email,
        request.preferred_datetime,
        request.contact_phone,
        request.demo_type,
        user["id"],
        user["role"],
    )


@router.get("/")
async def get_demos(
    status: Optional[str] = Query(None),
    product_name: Optional[str] = Query(None),
    page: int = Query(1),
    limit: int = Query(10),
    user: dict = Depends(authenticate),
):
    """Get all demos with filtering"""
    return await demoController.get_all_demos(
        status,
        product_name,
        page,
        limit,
        user["id"],
        user["role"],
    )


@router.get("/{demo_id}")
async def get_demo(
    demo_id: str,
    user: dict = Depends(authenticate),
):
    """Get a specific demo"""
    return await demoController.get_demo_by_id(demo_id, user["id"], user["role"])


@router.patch("/{demo_id}/status")
async def update_status(
    demo_id: str,
    request: UpdateStatusRequest,
    user: dict = Depends(authenticate),
):
    """Update demo status"""
    return await demoController.update_demo_status(
        demo_id,
        request.status,
        user["id"],
        user["role"],
    )


# ==================== NOTES & ACTION ITEMS ROUTES ====================

@router.post("/{demo_id}/notes")
async def add_notes(
    demo_id: str,
    request: AddNotesRequest,
    user: dict = Depends(authenticate),
):
    """Add post-demo notes and action items"""
    action_items_list = None
    if request.action_items:
        action_items_list = [item.dict() for item in request.action_items]
    
    return await demoController.add_notes_and_action_items(
        demo_id,
        request.pain_points,
        request.budget_signals,
        request.timeline,
        request.general_notes,
        action_items_list,
        user["id"],
        user["role"],
    )


@router.get("/{demo_id}/action-items")
async def get_action_items(
    demo_id: str,
    status: Optional[str] = Query(None),
    user: dict = Depends(authenticate),
):
    """Get action items for a demo"""
    return await demoController.get_action_items(demo_id, status)


@router.patch("/{demo_id}/action-items/{action_item_id}")
async def update_action_item(
    demo_id: str,
    action_item_id: str,
    request: UpdateActionItemRequest,
    user: dict = Depends(authenticate),
):
    """Update a specific action item"""
    return await demoController.update_action_item(
        demo_id,
        action_item_id,
        request.status,
        request.priority,
        request.deadline,
    )
