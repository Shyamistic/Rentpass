# Landlord routes - /api/landlords

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from models import LandlordSearchRequest, RiskScoreResponse, VerificationResult
from database import get_db, Tenant, LandlordVerification, generate_verification_id
from auth import verify_share_token
from services.ai_scoring import calculate_risk_assessment
from config import settings

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/search", response_model=RiskScoreResponse)
async def search_tenant(
    search_request: LandlordSearchRequest,
    db: Session = Depends(get_db)
):
    """
    Search for tenant by email and get risk assessment
    POST /api/landlords/search
    """
    tenant = db.query(Tenant).filter(Tenant.email == search_request.tenant_email).first()
    
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found or not registered"
        )
    
    # Calculate risk assessment
    risk_assessment = calculate_risk_assessment(tenant)
    
    logger.info(f"Landlord searched for tenant: {tenant.email}")
    
    return risk_assessment

@router.get("/verify/{share_token}", response_model=VerificationResult)
async def verify_tenant_by_token(
    share_token: str,
    landlord_email: str,
    db: Session = Depends(get_db)
):
    """
    Verify tenant using share token
    GET /api/landlords/verify/{share_token}?landlord_email=email
    """
    # Verify share token
    try:
        tenant_id = verify_share_token(share_token)
    except HTTPException:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired verification link"
        )
    
    # Get tenant
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    # Calculate risk assessment
    risk_assessment = calculate_risk_assessment(tenant)
    
    # Create verification record
    verification = LandlordVerification(
        id=generate_verification_id(),
        landlord_email=landlord_email,
        tenant_id=tenant_id,
        risk_score=risk_assessment["risk_score"],
        decision="approved" if risk_assessment["risk_level"] == "low" else "review_needed",
        decision_reason=risk_assessment["recommendation"],
        payment_status="pending",
        payment_amount_aed=settings.VERIFICATION_PRICE_AED
    )
    
    db.add(verification)
    db.commit()
    db.refresh(verification)
    
    logger.info(f"Verification created: {verification.id} for tenant {tenant.email}")
    
    return {
        "verification_id": verification.id,
        "tenant_email": tenant.email,
        "verified": True,
        "risk_score": risk_assessment["risk_score"],
        "employment_verified": tenant.employment_letter_verified,
        "income_verified": tenant.bank_statement_verified,
        "documents_verified": tenant.id_verified,
        "timestamp": verification.verification_timestamp,
        "valid_until": None  # Can be set based on business rules
    }

@router.get("/verification-history/{landlord_email}")
async def get_verification_history(
    landlord_email: str,
    db: Session = Depends(get_db)
):
    """
    Get verification history for a landlord
    GET /api/landlords/verification-history/{landlord_email}
    """
    verifications = db.query(LandlordVerification).filter(
        LandlordVerification.landlord_email == landlord_email
    ).order_by(LandlordVerification.verification_timestamp.desc()).all()
    
    history = []
    for verification in verifications:
        tenant = db.query(Tenant).filter(Tenant.id == verification.tenant_id).first()
        if tenant:
            history.append({
                "verification_id": verification.id,
                "tenant_email": tenant.email,
                "tenant_name": tenant.name,
                "risk_score": verification.risk_score,
                "decision": verification.decision,
                "timestamp": verification.verification_timestamp,
                "payment_status": verification.payment_status
            })
    
    return {
        "landlord_email": landlord_email,
        "total_verifications": len(history),
        "verifications": history
    }

@router.post("/payment/confirm/{verification_id}")
async def confirm_payment(
    verification_id: str,
    payment_reference: str,
    db: Session = Depends(get_db)
):
    """
    Confirm payment for verification
    POST /api/landlords/payment/confirm/{verification_id}
    """
    verification = db.query(LandlordVerification).filter(
        LandlordVerification.id == verification_id
    ).first()
    
    if not verification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Verification not found"
        )
    
    # Update payment status
    verification.payment_status = "completed"
    db.commit()
    
    logger.info(f"Payment confirmed for verification: {verification_id}")
    
    return {
        "success": True,
        "verification_id": verification_id,
        "payment_status": "completed",
        "message": "Payment confirmed successfully"
    }