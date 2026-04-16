from prisma import Prisma
from utils.errorHandler import AppError
from datetime import datetime, timedelta
from typing import Optional

prisma = Prisma()


# ==================== DASHBOARD OVERVIEW ====================
async def get_dashboard_overview(time_range: str = "month") -> dict:
    """Get dashboard overview with key metrics"""
    
    # Calculate date range
    start_date = datetime.now()
    if time_range == "week":
        start_date = start_date - timedelta(days=7)
    elif time_range == "month":
        start_date = start_date - timedelta(days=30)
    elif time_range == "quarter":
        start_date = start_date - timedelta(days=90)
    elif time_range == "year":
        start_date = start_date - timedelta(days=365)
    
    # Total demos
    total_demos = await prisma.demorequest.count()
    
    # Demos in current period
    demos_in_period = await prisma.demorequest.count(
        where={"created_at": {"gte": start_date}}
    )
    
    # Status breakdown
    status_breakdown = await prisma.demorequest.group_by(
        by=["status"],
        count=True,
    )
    
    # Conversion rate
    converted_demos = await prisma.demorequest.count(
        where={"status": "CONVERTED"}
    )
    conversion_rate = ((converted_demos / total_demos) * 100) if total_demos > 0 else 0
    
    # Active users
    active_users = await prisma.user.count(where={"is_active": True})
    
    # Open action items
    open_action_items = await prisma.actionitem.count(
        where={"status": "OPEN"}
    )
    
    return {
        "success": True,
        "message": "Dashboard overview retrieved successfully",
        "data": {
            "total_demos": total_demos,
            "demos_in_period": demos_in_period,
            "status_breakdown": [
                {"status": item["status"], "count": item["_count"]["id"]}
                for item in status_breakdown
            ],
            "conversion_rate": f"{conversion_rate:.2f}%",
            "active_users": active_users,
            "open_action_items": open_action_items,
            "time_range": time_range,
        },
    }


# ==================== DEMO ANALYTICS ====================
async def get_demo_analytics(product_name: Optional[str] = None, time_range: str = "month") -> dict:
    """Get demo analytics with conversion and completion rates"""
    
    start_date = datetime.now()
    if time_range == "week":
        start_date = start_date - timedelta(days=7)
    elif time_range == "month":
        start_date = start_date - timedelta(days=30)
    elif time_range == "quarter":
        start_date = start_date - timedelta(days=90)
    elif time_range == "year":
        start_date = start_date - timedelta(days=365)
    
    filter_dict = {"created_at": {"gte": start_date}}
    if product_name:
        filter_dict["product_name"] = product_name
    
    # Counts
    total_demos = await prisma.demorequest.count(where=filter_dict)
    completed_demos = await prisma.demorequest.count(
        where={**filter_dict, "status": "COMPLETED"}
    )
    converted_demos = await prisma.demorequest.count(
        where={**filter_dict, "status": "CONVERTED"}
    )
    lost_demos = await prisma.demorequest.count(
        where={**filter_dict, "status": "LOST"}
    )
    pending_demos = await prisma.demorequest.count(
        where={**filter_dict, "status": {"in": ["NEW", "SCHEDULED", "CONFIRMED", "FOLLOWUP"]}}
    )
    
    # Demos by type
    demos_by_type = await prisma.demorequest.group_by(
        by=["demo_type"],
        count=True,
        where=filter_dict,
    )
    
    # Average time to conversion
    completed_demos_data = await prisma.demorequest.find_many(
        where={**filter_dict, "completed_datetime": {"not": None}},
        select={"created_at": True, "completed_datetime": True},
    )
    
    avg_time_days = 0
    if completed_demos_data:
        total_seconds = sum(
            (demo.completed_datetime - demo.created_at).total_seconds()
            for demo in completed_demos_data
        )
        avg_time_days = (total_seconds / len(completed_demos_data)) / (24 * 3600)
    
    return {
        "success": True,
        "message": "Demo analytics retrieved successfully",
        "data": {
            "summary": {
                "total_demos": total_demos,
                "completed_demos": completed_demos,
                "converted_demos": converted_demos,
                "lost_demos": lost_demos,
                "pending_demos": pending_demos,
                "conversion_rate": f"{((converted_demos / total_demos) * 100) if total_demos > 0 else 0:.2f}%",
                "completion_rate": f"{((completed_demos / total_demos) * 100) if total_demos > 0 else 0:.2f}%",
                "avg_time_to_conversion_days": f"{avg_time_days:.2f}",
            },
            "demos_by_type": [
                {"type": item["demo_type"], "count": item["_count"]["id"]}
                for item in demos_by_type
            ],
            "time_range": time_range,
            "product_name": product_name or "All Products",
        },
    }


# ==================== PRODUCT PERFORMANCE ====================
async def get_product_performance() -> dict:
    """Get performance metrics for all products"""
    
    products = ["FastTrade99", "FastSales99", "FastHire99"]
    
    performance_data = []
    for product in products:
        total_demos = await prisma.demorequest.count(
            where={"product_name": product}
        )
        converted_demos = await prisma.demorequest.count(
            where={"product_name": product, "status": "CONVERTED"}
        )
        completed_demos = await prisma.demorequest.count(
            where={"product_name": product, "status": "COMPLETED"}
        )
        
        conversion_rate = ((converted_demos / total_demos) * 100) if total_demos > 0 else 0
        
        performance_data.append({
            "product_name": product,
            "total_demos": total_demos,
            "converted_demos": converted_demos,
            "completed_demos": completed_demos,
            "conversion_rate": f"{conversion_rate:.2f}%",
        })
    
    return {
        "success": True,
        "message": "Product performance retrieved successfully",
        "data": performance_data,
    }


# ==================== SALES REP PERFORMANCE ====================
async def get_sales_rep_performance(page: int = 1, limit: int = 10) -> dict:
    """Get performance metrics for sales representatives"""
    
    skip = (page - 1) * limit
    
    # Get all active sales reps
    sales_reps = await prisma.user.find_many(
        where={"role": "SALES", "is_active": True},
        select={"id": True, "name": True, "email": True},
        skip=skip,
        take=limit,
    )
    
    performance_data = []
    for rep in sales_reps:
        total_demos = await prisma.demorequest.count(
            where={"sales_rep_id": rep.id}
        )
        converted_demos = await prisma.demorequest.count(
            where={"sales_rep_id": rep.id, "status": "CONVERTED"}
        )
        completed_demos = await prisma.demorequest.count(
            where={"sales_rep_id": rep.id, "status": "COMPLETED"}
        )
        
        conversion_rate = ((converted_demos / total_demos) * 100) if total_demos > 0 else 0
        
        performance_data.append({
            **rep.__dict__,
            "total_demos": total_demos,
            "converted_demos": converted_demos,
            "completed_demos": completed_demos,
            "conversion_rate": f"{conversion_rate:.2f}%",
        })
    
    # Sort by conversion rate
    sorted_data = sorted(
        performance_data,
        key=lambda x: float(x["conversion_rate"].rstrip("%")),
        reverse=True
    )
    
    total = await prisma.user.count(where={"role": "SALES", "is_active": True})
    
    return {
        "success": True,
        "message": "Sales rep performance retrieved successfully",
        "data": sorted_data,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit,
        },
    }


# ==================== COMPANY ACTIVITY ====================
async def get_company_activity(page: int = 1, limit: int = 10) -> dict:
    """Get activity and engagement by company"""
    
    skip = (page - 1) * limit
    
    companies = await prisma.company.find_many(
        include={"demo_requests": True},
        order_by={"demo_requests": {"_count": "desc"}},
        skip=skip,
        take=limit,
    )
    
    activity_data = []
    for company in companies:
        completed = sum(1 for d in company.demo_requests if d.status == "COMPLETED")
        converted = sum(1 for d in company.demo_requests if d.status == "CONVERTED")
        conversion_rate = (
            ((converted / len(company.demo_requests)) * 100)
            if company.demo_requests
            else 0
        )
        
        last_demo_date = None
        if company.demo_requests:
            dates = [d.preferred_datetime for d in company.demo_requests]
            last_demo_date = max(dates)
        
        activity_data.append({
            "company_id": company.id,
            "company_name": company.name,
            "total_demos": len(company.demo_requests),
            "completed_demos": completed,
            "converted_demos": converted,
            "conversion_rate": f"{conversion_rate:.2f}%",
            "products": list(set(d.product_name for d in company.demo_requests)),
            "last_demo_date": last_demo_date,
        })
    
    total = await prisma.company.count()
    
    return {
        "success": True,
        "message": "Company activity retrieved successfully",
        "data": activity_data,
        "pagination": {
            "total": total,
            "page": page,
            "limit": limit,
            "pages": (total + limit - 1) // limit,
        },
    }


# ==================== ACTION ITEMS ANALYTICS ====================
async def get_action_items_analytics() -> dict:
    """Get action items status, priority, and workload"""
    
    # Total action items
    total_action_items = await prisma.actionitem.count()
    
    # By status
    by_status = await prisma.actionitem.group_by(
        by=["status"],
        count=True,
    )
    
    # By priority
    by_priority = await prisma.actionitem.group_by(
        by=["priority"],
        count=True,
    )
    
    # Overdue items
    overdue_items = await prisma.actionitem.count(
        where={
            "deadline": {"lt": datetime.now()},
            "status": {"not": "COMPLETED"},
        }
    )
    
    # Due this week
    week_start = datetime.now()
    week_start = week_start - timedelta(days=week_start.weekday())
    week_end = week_start + timedelta(days=7)
    
    due_this_week = await prisma.actionitem.count(
        where={
            "deadline": {"gte": week_start, "lte": week_end},
            "status": {"not": "COMPLETED"},
        }
    )
    
    # Top owners
    top_owners_raw = await prisma.actionitem.group_by(
        by=["owner_id"],
        count=True,
        order_by={"_count": {"id": "desc"}},
        take=5,
    )
    
    top_owners = []
    for item in top_owners_raw:
        user = await prisma.user.find_unique(
            where={"id": item["owner_id"]},
            select={"id": True, "name": True, "email": True},
        )
        if user:
            top_owners.append({
                **user.__dict__,
                "open_tasks": item["_count"]["id"],
            })
    
    return {
        "success": True,
        "message": "Action items analytics retrieved successfully",
        "data": {
            "summary": {
                "total_action_items": total_action_items,
                "overdue_items": overdue_items,
                "due_this_week": due_this_week,
            },
            "by_status": [
                {"status": item["status"], "count": item["_count"]["id"]}
                for item in by_status
            ],
            "by_priority": [
                {"priority": item["priority"], "count": item["_count"]["id"]}
                for item in by_priority
            ],
            "top_owners": top_owners,
        },
    }


# ==================== FEATURE REQUESTS ANALYTICS ====================
async def get_feature_requests_analytics() -> dict:
    """Get feature requests by status, product, and priority"""
    
    # Total feature requests
    total_requests = await prisma.featurerequest.count()
    
    # By status
    by_status = await prisma.featurerequest.group_by(
        by=["status"],
        count=True,
    )
    
    # By product
    by_product = await prisma.featurerequest.group_by(
        by=["product_name"],
        count=True,
    )
    
    # By priority
    by_priority = await prisma.featurerequest.group_by(
        by=["priority"],
        count=True,
    )
    
    # Unassigned requests
    unassigned_requests = await prisma.featurerequest.count(
        where={"assigned_to_id": None}
    )
    
    return {
        "success": True,
        "message": "Feature requests analytics retrieved successfully",
        "data": {
            "summary": {
                "total_requests": total_requests,
                "unassigned_requests": unassigned_requests,
            },
            "by_status": [
                {"status": item["status"], "count": item["_count"]["id"]}
                for item in by_status
            ],
            "by_product": [
                {"product": item["product_name"], "count": item["_count"]["id"]}
                for item in by_product
            ],
            "by_priority": [
                {"priority": item["priority"], "count": item["_count"]["id"]}
                for item in by_priority
            ],
        },
    }


# ==================== TIMELINE ANALYTICS ====================
async def get_timeline_analytics() -> dict:
    """Get trends over the last 30 days"""
    
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    daily_demos = await prisma.demorequest.find_many(
        where={"created_at": {"gte": thirty_days_ago}},
        select={"created_at": True, "status": True},
    )
    
    # Group by date
    demos_by_date = {}
    for demo in daily_demos:
        date_str = demo.created_at.strftime("%Y-%m-%d")
        if date_str not in demos_by_date:
            demos_by_date[date_str] = {"created": 0, "completed": 0, "converted": 0}
        
        demos_by_date[date_str]["created"] += 1
        if demo.status == "COMPLETED":
            demos_by_date[date_str]["completed"] += 1
        if demo.status == "CONVERTED":
            demos_by_date[date_str]["converted"] += 1
    
    daily_data = [
        {"date": date, **data}
        for date, data in sorted(demos_by_date.items())
    ]
    
    return {
        "success": True,
        "message": "Timeline analytics retrieved successfully",
        "data": {
            "period": "last_30_days",
            "daily_data": daily_data,
        },
    }
