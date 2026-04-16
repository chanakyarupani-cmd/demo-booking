from prisma import Prisma
from fastapi import HTTPException
from utils.errorHandler import AppError
from datetime import datetime
from typing import Optional, List

prisma = Prisma()


# ==================== CREATE DEMO REQUEST ====================
async def create_demo_request(
    product_name: str,
    company_name: str,
    contact_name: str,
    contact_email: str,
    preferred_datetime: datetime,
    contact_phone: Optional[str] = None,
    demo_type: str = "STANDARD",
    user_id: Optional[str] = None,
    user_role: Optional[str] = None,
) -> dict:
    """Create a new demo request"""
    
    # Validation
    if not all([product_name, company_name, contact_name, contact_email, preferred_datetime]):
        raise AppError("Missing required fields", 400)
    
    valid_products = ["FastTrade99", "FastSales99", "FastHire99"]
    if product_name not in valid_products:
        raise AppError(f"Invalid product. Must be one of: {', '.join(valid_products)}", 400)
    
    # Check if preferred date is in the future
    if preferred_datetime < datetime.now():
        raise AppError("Preferred date/time must be in the future", 400)
    
    # Create or find company
    company = await prisma.company.find_unique(where={"name": company_name})
    if not company:
        company = await prisma.company.create(data={"name": company_name})
    
    # Create demo request
    demo_request = await prisma.demorequest.create(
        data={
            "product_name": product_name,
            "company_id": company.id,
            "contact_name": contact_name,
            "contact_email": contact_email,
            "contact_phone": contact_phone,
            "preferred_datetime": preferred_datetime,
            "demo_type": demo_type,
            "status": "NEW",
            "sales_rep_id": user_id if user_role == "SALES" else None,
        },
        include={
            "company": True,
            "sales_rep": True,
            "tech_rep": True,
        },
    )
    
    return {
        "success": True,
        "message": "Demo request created successfully",
        "data": demo_request,
    }


# ==================== GET ALL DEMOS ====================
async def get_all_demos(
    status: Optional[str] = None,
    product_name: Optional[str] = None,
    page: int = 1,
    limit: int = 10,
    user_id: Optional[str] = None,
    user_role: Optional[str] = None,
) -> dict:
    """Get all demos with filtering"""
    
    filter_dict = {}
    
    if status:
        filter_dict["status"] = status
    if product_name:
        filter_dict["product_name"] = product_name
    
    # Role-based filtering
    if user_role == "SALES":
        filter_dict["sales_rep_id"] = user_id
    elif user_role == "TECH":
        filter_dict["tech_rep_id"] = user_id
    # ADMIN and MANAGEMENT can see all
    
    skip = (page - 1) * limit
    
    demos = await prisma.demorequest.find_many(
        where=filter_dict,
        include={
            "company": True,
            "sales_rep": {
                "select": {"id": True, "name": True, "email": True},
            },
            "tech_rep": {
                "select": {"id": True, "name": True, "email": True},
            },
            "notes": True,
            "action_items": True,
            "feature_requests": True,
        },
        order_by={"created_at": "desc"},
        skip=skip,
        take=limit,
    )
    
    total = await prisma.demorequest.count(where=filter_dict)
    
    return {
        "success": True,
        "message": "Demos retrieved successfully",
        "data": demos,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit,
        },
    }


# ==================== GET SINGLE DEMO ====================
async def get_demo_by_id(demo_id: str, user_id: Optional[str] = None, user_role: Optional[str] = None) -> dict:
    """Get a single demo request"""
    
    demo = await prisma.demorequest.find_unique(
        where={"id": demo_id},
        include={
            "company": True,
            "sales_rep": {
                "select": {"id": True, "name": True, "email": True, "role": True},
            },
            "tech_rep": {
                "select": {"id": True, "name": True, "email": True, "role": True},
            },
            "notes": True,
            "action_items": {
                "include": {
                    "owner": {
                        "select": {"id": True, "name": True, "email": True},
                    },
                },
            },
            "feature_requests": True,
        },
    )
    
    if not demo:
        raise AppError("Demo request not found", 404)
    
    # Check access permissions
    if (user_role not in ["ADMIN", "MANAGEMENT"] and 
        demo.sales_rep_id != user_id and 
        demo.tech_rep_id != user_id):
        raise AppError("You do not have permission to view this demo", 403)
    
    return {
        "success": True,
        "message": "Demo retrieved successfully",
        "data": demo,
    }


# ==================== UPDATE DEMO STATUS ====================
async def update_demo_status(
    demo_id: str,
    status: str,
    user_id: Optional[str] = None,
    user_role: Optional[str] = None,
) -> dict:
    """Update demo status"""
    
    valid_statuses = ["NEW", "SCHEDULED", "CONFIRMED", "COMPLETED", "FOLLOWUP", "CONVERTED", "LOST"]
    
    if status not in valid_statuses:
        raise AppError(f"Invalid status. Must be one of: {', '.join(valid_statuses)}", 400)
    
    # Find demo
    demo = await prisma.demorequest.find_unique(where={"id": demo_id})
    if not demo:
        raise AppError("Demo request not found", 404)
    
    # Check permissions
    if (user_role not in ["ADMIN", "MANAGEMENT"] and 
        demo.sales_rep_id != user_id and 
        demo.tech_rep_id != user_id):
        raise AppError("You do not have permission to update this demo", 403)
    
    # Update status
    update_data = {"status": status}
    
    # Auto-set completion datetime
    if status in ["COMPLETED", "CONVERTED", "LOST"]:
        update_data["completed_datetime"] = datetime.now()
    
    updated_demo = await prisma.demorequest.update(
        where={"id": demo_id},
        data=update_data,
        include={
            "company": True,
            "sales_rep": {"select": {"id": True, "name": True, "email": True}},
            "tech_rep": {"select": {"id": True, "name": True, "email": True}},
            "notes": True,
            "action_items": True,
        },
    )
    
    return {
        "success": True,
        "message": "Demo status updated successfully",
        "data": updated_demo,
    }


# ==================== ADD NOTES & ACTION ITEMS ====================
async def add_notes_and_action_items(
    demo_id: str,
    pain_points: Optional[str] = None,
    budget_signals: Optional[str] = None,
    timeline: Optional[str] = None,
    general_notes: Optional[str] = None,
    action_items: Optional[List[dict]] = None,
    user_id: Optional[str] = None,
    user_role: Optional[str] = None,
) -> dict:
    """Add post-demo notes and action items"""
    
    # Find demo
    demo = await prisma.demorequest.find_unique(where={"id": demo_id})
    if not demo:
        raise AppError("Demo request not found", 404)
    
    # Check permissions
    if (user_role not in ["ADMIN", "MANAGEMENT"] and 
        demo.sales_rep_id != user_id and 
        demo.tech_rep_id != user_id):
        raise AppError("You do not have permission to update this demo", 403)
    
    # Create or update notes
    note = await prisma.note.find_first(where={"demo_request_id": demo_id})
    
    note_data = {
        "pain_points": pain_points or (note.pain_points if note else None),
        "budget_signals": budget_signals or (note.budget_signals if note else None),
        "timeline": timeline or (note.timeline if note else None),
        "general_notes": general_notes or (note.general_notes if note else None),
    }
    
    if note:
        note = await prisma.note.update(
            where={"id": note.id},
            data=note_data,
        )
    else:
        note = await prisma.note.create(
            data={
                "demo_request_id": demo_id,
                **note_data,
            },
        )
    
    # Create action items if provided
    created_action_items = []
    if action_items:
        for item in action_items:
            action_item = await prisma.actionitem.create(
                data={
                    "demo_request_id": demo_id,
                    "title": item["title"],
                    "description": item.get("description"),
                    "owner_id": item.get("owner_id", user_id),
                    "priority": item.get("priority", "MEDIUM"),
                    "deadline": item.get("deadline"),
                },
                include={
                    "owner": {"select": {"id": True, "name": True, "email": True}},
                },
            )
            created_action_items.append(action_item)
    
    return {
        "success": True,
        "message": "Notes and action items added successfully",
        "data": {
            "note": note,
            "action_items": created_action_items,
        },
    }


# ==================== GET ACTION ITEMS FOR DEMO ====================
async def get_action_items(demo_id: str, status: Optional[str] = None) -> dict:
    """Get action items for a specific demo"""
    
    # Verify demo exists
    demo = await prisma.demorequest.find_unique(where={"id": demo_id})
    if not demo:
        raise AppError("Demo request not found", 404)
    
    filter_dict = {"demo_request_id": demo_id}
    if status:
        filter_dict["status"] = status
    
    action_items = await prisma.actionitem.find_many(
        where=filter_dict,
        include={
            "owner": {"select": {"id": True, "name": True, "email": True}},
        },
        order_by={"deadline": "asc"},
    )
    
    return {
        "success": True,
        "message": "Action items retrieved successfully",
        "data": action_items,
    }


# ==================== UPDATE ACTION ITEM ====================
async def update_action_item(
    demo_id: str,
    action_item_id: str,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    deadline: Optional[datetime] = None,
) -> dict:
    """Update a specific action item"""
    
    # Verify demo exists
    demo = await prisma.demorequest.find_unique(where={"id": demo_id})
    if not demo:
        raise AppError("Demo request not found", 404)
    
    # Find action item
    action_item = await prisma.actionitem.find_unique(where={"id": action_item_id})
    if not action_item or action_item.demo_request_id != demo_id:
        raise AppError("Action item not found", 404)
    
    update_data = {}
    if status:
        update_data["status"] = status
    if priority:
        update_data["priority"] = priority
    if deadline:
        update_data["deadline"] = deadline
        if status == "COMPLETED":
            update_data["completed_at"] = datetime.now()
    
    updated_action_item = await prisma.actionitem.update(
        where={"id": action_item_id},
        data=update_data,
        include={
            "owner": {"select": {"id": True, "name": True, "email": True}},
        },
    )
    
    return {
        "success": True,
        "message": "Action item updated successfully",
        "data": updated_action_item,
    }
