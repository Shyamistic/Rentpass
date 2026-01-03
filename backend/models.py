from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid

Base = declarative_base()

class Tenant(Base):
    __tablename__ = "tenants"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=False)
    name = Column(String, nullable=False)
    nationality = Column(String, nullable=False)
    monthly_income = Column(Float, nullable=False)
    id_number = Column(String, nullable=False)
    id_type = Column(String, nullable=False)
    employer_name = Column(String)
    job_title = Column(String)
    
    # Verification Status
    employment_verified = Column(Boolean, default=False)
    income_verified = Column(Boolean, default=False)
    documents_verified = Column(Boolean, default=False)
    verification_score = Column(Float, default=0.0)
    profile_complete = Column(Boolean, default=False)
    
    # Subscription
    subscription_type = Column(String, default="free")  # free, premium, enterprise
    subscription_expires = Column(DateTime)
    verifications_used = Column(Integer, default=0)
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    last_login = Column(DateTime)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    documents = relationship("Document", back_populates="tenant")
    verifications = relationship("Verification", back_populates="tenant")

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    document_type = Column(String, nullable=False)  # employment, bank_statement, id
    file_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    mime_type = Column(String, nullable=False)
    
    # AI Analysis Results
    ocr_data = Column(JSON)
    verification_status = Column(String, default="pending")  # pending, verified, rejected
    confidence_score = Column(Float, default=0.0)
    ai_analysis = Column(JSON)
    
    # Metadata
    uploaded_at = Column(DateTime, server_default=func.now())
    verified_at = Column(DateTime)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="documents")

class Verification(Base):
    __tablename__ = "verifications"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    tenant_id = Column(String, ForeignKey("tenants.id"), nullable=False)
    landlord_email = Column(String, nullable=False)
    
    # Risk Assessment
    overall_score = Column(Float, nullable=False)
    employment_score = Column(Float, nullable=False)
    income_score = Column(Float, nullable=False)
    document_score = Column(Float, nullable=False)
    credit_score = Column(Float, nullable=False)
    behavioral_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)
    recommendation = Column(String, nullable=False)
    
    # Payment
    payment_status = Column(String, default="pending")  # pending, completed, failed
    payment_id = Column(String)
    amount_paid = Column(Float)
    
    # Report
    report_generated = Column(Boolean, default=False)
    report_path = Column(String)
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now())
    expires_at = Column(DateTime)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="verifications")

class Landlord(Base):
    __tablename__ = "landlords"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    phone = Column(String)
    company_name = Column(String)
    license_number = Column(String)
    
    # Subscription
    subscription_type = Column(String, default="pay_per_use")
    verifications_remaining = Column(Integer, default=0)
    
    # Metadata
    created_at = Column(DateTime, server_default=func.now())
    last_login = Column(DateTime)
    is_active = Column(Boolean, default=True)

class Analytics(Base):
    __tablename__ = "analytics"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    event_type = Column(String, nullable=False)  # registration, verification, payment
    user_id = Column(String)
    user_type = Column(String)  # tenant, landlord
    metadata = Column(JSON)
    created_at = Column(DateTime, server_default=func.now())

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String)
    action = Column(String, nullable=False)
    resource = Column(String)
    details = Column(JSON)
    ip_address = Column(String)
    user_agent = Column(String)
    created_at = Column(DateTime, server_default=func.now())