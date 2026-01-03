# Tenant routes - /api/tenants

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import Optional
import logging

from models import TenantCreate, TenantProfile, TokenResponse, TenantUpdate
from database import get_db, Tenant, generate_tenant_id
from auth import create_access_token, verify_token, JWT_EXPIRATION_HOURS
from services.storage import upload_document
from services.ai_scoring import calculate_verification_score

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/register", response_model=TokenResponse)
async def register_tenant(tenant_data: TenantCreate, db: Session = Depends(get_db)):
    """
    Register new tenant account
    POST /api/tenants/register
    """
    # Check if email already exists
    existing = db.query(Tenant).filter(Tenant.email == tenant_data.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Create new tenant
    tenant = Tenant(
        id=generate_tenant_id(),
        email=tenant_data.email,
        phone=tenant_data.phone,
        name=tenant_data.name,
        nationality=tenant_data.nationality,
        monthly_income=tenant_data.monthly_income,
        id_number=tenant_data.id_number,
        id_type=tenant_data.id_type,
        employment_status="pending",
        verification_score=0.0
    )
    
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    
    # Create access token
    access_token = create_access_token(
        data={"sub": tenant.id, "email": tenant.email},
        expires_delta=timedelta(hours=JWT_EXPIRATION_HOURS)
    )
    
    logger.info(f"New tenant registered: {tenant.id}")
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": JWT_EXPIRATION_HOURS * 3600
    }

@router.get("/profile", response_model=TenantProfile)
async def get_profile(tenant_id: str = Depends(verify_token), db: Session = Depends(get_db)):
    """
    Get tenant profile
    GET /api/tenants/profile
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    return tenant

@router.put("/profile", response_model=TenantProfile)
async def update_profile(
    updates: TenantUpdate,
    tenant_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Update tenant profile
    PUT /api/tenants/profile
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    # Update fields
    if updates.name:
        tenant.name = updates.name
    if updates.monthly_income:
        tenant.monthly_income = updates.monthly_income
    if updates.employment_status:
        tenant.employment_status = updates.employment_status
    if updates.employer_name:
        tenant.employer_name = updates.employer_name
    
    db.commit()
    db.refresh(tenant)
    
    logger.info(f"Tenant profile updated: {tenant_id}")
    return tenant

@router.post("/upload-document/{document_type}")
async def upload_document_handler(
    document_type: str,
    file: UploadFile = File(...),
    tenant_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Upload tenant document (employment letter, bank statement, ID)
    POST /api/tenants/upload-document/{document_type}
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
    
    # Upload to S3
    try:
        file_url = await upload_document(file, tenant_id, document_type)
    except Exception as e:
        logger.error(f"Document upload failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document upload failed"
        )
    
    # Update tenant record
    if document_type == "employment":
        tenant.employment_letter_url = file_url
    elif document_type == "bank_statement":
        tenant.bank_statement_url = file_url
    elif document_type == "id":
        tenant.id_document_url = file_url
    
    db.commit()
    
    logger.info(f"Document uploaded for tenant {tenant_id}: {document_type}")
    
    return {
        "success": True,
        "document_type": document_type,
        "file_url": file_url,
        "message": "Document uploaded successfully"
    }

@router.get("/verification-status")
async def get_verification_status(
    tenant_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Get tenant verification status
    GET /api/tenants/verification-status
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    return {
        "tenant_id": tenant.id,
        "profile_complete": tenant.profile_complete,
        "employment_verified": tenant.employment_letter_verified,
        "bank_verified": tenant.bank_statement_verified,
        "id_verified": tenant.id_verified,
        "verification_score": tenant.verification_score,
        "documents_ready_for_share": all([
            tenant.employment_letter_verified,
            tenant.bank_statement_verified,
            tenant.id_verified
        ])
    }

@router.get("/share-link")
async def generate_share_link(
    tenant_id: str = Depends(verify_token),
    db: Session = Depends(get_db)
):
    """
    Generate shareable link for landlord verification
    GET /api/tenants/share-link
    """
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found"
        )
    
    if not tenant.profile_complete:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Complete your profile before generating share link"
        )
    
    # Generate shareable token
    share_token = create_access_token(
        data={"sub": tenant.id, "type": "share"},
        expires_delta=timedelta(days=30)
    )
    
    share_link = f"https://rentalpassport.ae/verify?token={share_token}"
    
    return {
        "share_link": share_link,
        "expires_in_days": 30,
        "message": "Share this link with landlords to verify your profile"
    }