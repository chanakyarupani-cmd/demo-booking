from fastapi import APIRouter, Depends, Query
from controllers import analyticsController
from middleware.auth import authenticate, authorize
from typing import Optional

router = APIRouter(prefix="/analytics", tags=["analytics"])


# ==================== DASHBOARD & OVERVIEW ====================

@router.get("/dashboard/overview")
async def dashboard_overview(
    time_range: str = Query("month"),
    user: dict = Depends(authorize("ADMIN", "MANAGEMENT")),
):
    """Get dashboard overview with key metrics"""
    return await analyticsController.get_dashboard_overview(time_range)


# ==================== DEMO ANALYTICS ====================

@router.get("/demos")
async def demo_analytics(
    product_name: Optional[str] = Query(None),
    time_range: str = Query("month"),
    user: dict = Depends(authorize("ADMIN", "MANAGEMENT", "SALES")),
):
    """Get demo analytics"""
    return await analyticsController.get_demo_analytics(product_name, time_range)


# ==================== PRODUCT ANALYTICS ====================

@router.get("/products/performance")
async def product_performance(
    user: dict = Depends(authorize("ADMIN", "MANAGEMENT")),
):
    """Get product performance metrics"""
    return await analyticsController.get_product_performance()


# ==================== SALES REP PERFORMANCE ====================

@router.get("/sales-reps/performance")
async def sales_rep_performance(
    page: int = Query(1),
    limit: int = Query(10),
    user: dict = Depends(authorize("ADMIN", "MANAGEMENT")),
):
    """Get sales rep performance"""
    return await analyticsController.get_sales_rep_performance(page, limit)


# ==================== COMPANY ANALYTICS ====================

@router.get("/companies/activity")
async def company_activity(
    page: int = Query(1),
    limit: int = Query(10),
    user: dict = Depends(authorize("ADMIN", "MANAGEMENT", "SALES")),
):
    """Get company activity"""
    return await analyticsController.get_company_activity(page, limit)


# ==================== ACTION ITEMS ANALYTICS ====================

@router.get("/action-items")
async def action_items_analytics(
    user: dict = Depends(authorize("ADMIN", "MANAGEMENT")),
):
    """Get action items analytics"""
    return await analyticsController.get_action_items_analytics()


# ==================== FEATURE REQUESTS ANALYTICS ====================

@router.get("/feature-requests")
async def feature_requests_analytics(
    user: dict = Depends(authorize("ADMIN", "MANAGEMENT")),
):
    """Get feature requests analytics"""
    return await analyticsController.get_feature_requests_analytics()


# ==================== TIMELINE ANALYTICS ====================

@router.get("/timeline")
async def timeline_analytics(
    user: dict = Depends(authorize("ADMIN", "MANAGEMENT")),
):
    """Get timeline analytics"""
    return await analyticsController.get_timeline_analytics()
