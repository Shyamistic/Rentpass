# Health Check Route

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from database import get_db

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/health")
async def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint
    GET /api/health
    """
    
    try:
        # Test database connection
        db.execute("SELECT 1")
        db_connected = True
    except Exception as e:
        logger.error(f"Database health check failed: {str(e)}")
        db_connected = False
    
    return {
        "status": "healthy" if db_connected else "degraded",
        "service": "RENTAL PASSPORT API",
        "version": "1.0.0",
        "timestamp": datetime.utcnow().isoformat(),
        "database_connected": db_connected,
        "s3_connected": True,  # Can be enhanced with actual S3 test
        "checks": {
            "database": "ok" if db_connected else "error",
            "api": "ok",
            "timestamp": datetime.utcnow().isoformat()
        }
    }

@router.get("/health/ready")
async def readiness_check(db: Session = Depends(get_db)):
    """
    Readiness probe for load balancers
    GET /api/health/ready
    """
    
    try:
        db.execute("SELECT 1")
        ready = True
    except:
        ready = False
    
    return {
        "ready": ready,
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/health/live")
async def liveness_check():
    """
    Liveness probe for Kubernetes
    GET /api/health/live
    """
    
    return {
        "alive": True,
        "timestamp": datetime.utcnow().isoformat()
    }