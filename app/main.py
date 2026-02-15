"""
Titan-Ledger - High-Performance API Validation System
Main FastAPI application entry point
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.routers.naive import router as naive_router
from app.routers.optimized import router as optimized_router
from app.core.database import create_pool, close_pool


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for application startup and shutdown.
    
    Startup:
    - Initialize database connection pool
    
    Shutdown:
    - Close database connection pool gracefully
    """
    # Startup
    print("\n" + "=" * 60)
    print("🚀 APPLICATION STARTUP")
    print("=" * 60)
    print("Startup: Connecting to DB...")
    
    # Create the global database connection pool
    await create_pool()
    
    print("Startup: Success!")
    print("✅ Application is ready to accept requests")
    print("=" * 60 + "\n")
    
    yield
    
    # Shutdown
    print("\n" + "=" * 60)
    print("🛑 APPLICATION SHUTDOWN")
    print("=" * 60)
    
    # Close the global database connection pool
    await close_pool()
    
    print("✅ Shutdown complete")
    print("=" * 60 + "\n")


# Initialize FastAPI application with lifespan management
app = FastAPI(
    title="Titan-Ledger",
    description="High-Performance API Validation System for Transaction Processing",
    version="1.0.0",
    lifespan=lifespan
)

# Include routers with EXACT prefixes as specified
app.include_router(naive_router, prefix="/api/v1/naive", tags=["Naive"])
app.include_router(optimized_router, prefix="/api/v1/optimized", tags=["Optimized"])


@app.get("/")
def root():
    """Root endpoint - health check"""
    return {"message": "Titan-Ledger is running"}


@app.get("/health")
def health_check():
    """Detailed health check endpoint"""
    return {
        "status": "healthy",
        "service": "Titan-Ledger",
        "version": "1.0.0"
    }