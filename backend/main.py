import os
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from prisma import Prisma
from routes import userRoutes, demoRoutes, featureRequestRoutes, analyticsRoutes
from utils.errorHandler import error_handler

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Product Demo Booking & Tracking Platform",
    description="A centralized platform for managing product demos across FastTrade99, FastSales99, and FastHire99",
    version="1.0.0",
)

# Initialize Prisma
prisma = Prisma()


# ==================== MIDDLEWARE ====================

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:3000")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== STARTUP & SHUTDOWN ====================

@app.on_event("startup")
async def startup():
    """Connect to Prisma on startup"""
    await prisma.connect()
    print("✓ Connected to database")
    print(f"✓ Backend running on port {os.getenv('PORT', 5000)}")


@app.on_event("shutdown")
async def shutdown():
    """Disconnect from Prisma on shutdown"""
    await prisma.disconnect()
    print("✓ Disconnected from database")


# ==================== HEALTH CHECK ====================

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"success": True, "message": "Server is running"}


# ==================== ROUTES ====================

# Include routers
app.include_router(userRoutes.router)
app.include_router(demoRoutes.router)
app.include_router(featureRequestRoutes.router)
app.include_router(analyticsRoutes.router)


# ==================== 404 HANDLER ====================

@app.get("/{path_name:path}", status_code=404)
async def not_found(path_name: str):
    """404 Not Found handler"""
    return {
        "success": False,
        "message": "Route not found",
    }


# ==================== ERROR HANDLER ====================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global error handler"""
    return await error_handler(request, exc)


# ==================== RUN SERVER ====================

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", 5000))
    environment = os.getenv("ENVIRONMENT", "development")
    
    uvicorn.run(
        "main:app",  # This file is main.py
        host="0.0.0.0",
        port=port,
        reload=environment == "development",
        log_level="info",
    )
