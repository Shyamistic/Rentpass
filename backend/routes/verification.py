# Verification routes - /api/verify

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime
import logging

from models import VerificationRequest, DocumentVerificationResult
from database import get_db, Tenant, DocumentVerificationLog, generate_verification_id
from auth import verify_token
from services.ai_scoring import calculate_verification_score, get_improvement_suggestions

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/document/{document_type}")
async def verify_document(
    document_type: str,
    tenant_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Verify uploaded document using OCR and AI
    POST /api/verify/document/{document_type}
    """
    if document_type not in ["employment", "bank_statement", "id"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid document type"
        )
    
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    # Check if document exists
    document_url = None
    if document_type == "employment":
        document_url = tenant.employment_letter_url
    elif document_type == "bank_statement":
        document_url = tenant.bank_statement_url
    elif document_type == "id":
        document_url = tenant.id_document_url
    
    if not document_url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No {document_type} document uploaded"
        )
    
    # Simulate OCR and verification process
    # In production, this would integrate with actual OCR services
    verification_result = "verified"
    ocr_confidence = 0.95
    extracted_data = {
        "document_type": document_type,
        "confidence": ocr_confidence,
        "verified_at": datetime.utcnow().isoformat()
    }
    
    # Update tenant verification status
    if document_type == "employment":
        tenant.employment_letter_verified = True
    elif document_type == "bank_statement":
        tenant.bank_statement_verified = True
    elif document_type == "id":
        tenant.id_verified = True
    
    # Update verification score
    tenant.verification_score = calculate_verification_score(tenant)
    
    # Check if profile is complete
    tenant.profile_complete = all([
        tenant.employment_letter_verified,
        tenant.bank_statement_verified,
        tenant.id_verified,
        tenant.name,
        tenant.nationality,
        tenant.monthly_income > 0
    ])
    
    # Create verification log
    log_entry = DocumentVerificationLog(
        id=generate_verification_id(),
        tenant_id=tenant_id,
        document_type=document_type,
        ocr_confidence=ocr_confidence,
        verification_result=verification_result,
        extracted_data=extracted_data
    )
    
    db.add(log_entry)
    db.commit()
    db.refresh(tenant)
    
    logger.info(f"Document verified for tenant {tenant_id}: {document_type}")
    
    return {
        "document_type": document_type,
        "verified": True,
        "ocr_confidence": ocr_confidence,
        "extracted_data": extracted_data,
        "verification_timestamp": datetime.utcnow(),
        "new_verification_score": tenant.verification_score
    }

@router.get("/status")
async def get_verification_status(
    tenant_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Get comprehensive verification status
    GET /api/verify/status
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    # Get improvement suggestions
    suggestions = get_improvement_suggestions(tenant)
    
    return {
        "tenant_id": tenant.id,
        "verification_score": tenant.verification_score,
        "profile_complete": tenant.profile_complete,
        "documents": {
            "employment": {
                "uploaded": tenant.employment_letter_url is not None,
                "verified": tenant.employment_letter_verified
            },
            "bank_statement": {
                "uploaded": tenant.bank_statement_url is not None,
                "verified": tenant.bank_statement_verified
            },
            "id": {
                "uploaded": tenant.id_document_url is not None,
                "verified": tenant.id_verified
            }
        },
        "ready_for_sharing": tenant.profile_complete,
        "improvement_suggestions": suggestions,
        "last_updated": tenant.updated_at
    }

@router.post("/complete-profile")
async def complete_profile_verification(
    tenant_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Mark profile as complete after all verifications
    POST /api/verify/complete-profile
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    # Check if all documents are verified
    all_verified = all([
        tenant.employment_letter_verified,
        tenant.bank_statement_verified,
        tenant.id_verified
    ])
    
    if not all_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="All documents must be verified before completing profile"
        )
    
    # Update profile status
    tenant.profile_complete = True
    tenant.verification_score = calculate_verification_score(tenant)
    
    db.commit()
    db.refresh(tenant)
    
    logger.info(f"Profile completed for tenant: {tenant_id}")
    
    return {
        "success": True,
        "profile_complete": True,
        "verification_score": tenant.verification_score,
        "message": "Profile verification completed successfully"
    }