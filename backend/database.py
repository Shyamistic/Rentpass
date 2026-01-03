# Database models and connection

from sqlalchemy import create_engine, Column, String, Float, DateTime, Boolean, Integer, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from datetime import datetime
import uuid
import asyncio

from config import settings

# Database setup
engine = create_engine(
    settings.DATABASE_URL,
    echo=not settings.PRODUCTION,
    pool_pre_ping=True,
    pool_recycle=3600,
    poolclass=NullPool if settings.PRODUCTION else None
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# Helper function
def generate_tenant_id():
    """Generate unique tenant ID"""
    return f"tenant_{str(uuid.uuid4())[:8]}"

def generate_verification_id():
    """Generate unique verification ID"""
    return f"verify_{str(uuid.uuid4())[:8]}"

# Models
class Tenant(Base):
    __tablename__ = "tenants"
    
    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String, unique=True, index=True)
    name = Column(String)
    nationality = Column(String)
    
    # Employment
    employment_status = Column(String)  # employed, self-employed, freelance
    employer_name = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    employment_letter_url = Column(String, nullable=True)
    employment_letter_verified = Column(Boolean, default=False)
    
    # Financial
    monthly_income = Column(Float)
    income_currency = Column(String, default="AED")
    bank_statement_url = Column(String, nullable=True)
    bank_statement_verified = Column(Boolean, default=False)
    
    # Identity
    id_number = Column(String, unique=True)
    id_type = Column(String)  # passport, emirates_id, driving_license
    id_document_url = Column(String, nullable=True)
    id_verified = Column(Boolean, default=False)
    
    # Profile
    rental_history = Column(JSON, nullable=True)  # Previous rental experiences
    profile_complete = Column(Boolean, default=False)
    verification_score = Column(Float, default=0.0)  # 0-10 scale
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Privacy
    passport_encrypted = Column(String, nullable=True)
    employment_encrypted = Column(String, nullable=True)
    bank_encrypted = Column(String, nullable=True)

class LandlordVerification(Base):
    __tablename__ = "landlord_verifications"
    
    id = Column(String, primary_key=True, index=True)
    landlord_email = Column(String, index=True)
    tenant_id = Column(String, index=True)
    verification_timestamp = Column(DateTime, default=datetime.utcnow)
    risk_score = Column(Float)  # 0-10 scale
    decision = Column(String, nullable=True)  # approved, rejected, review_needed
    decision_reason = Column(Text, nullable=True)
    payment_status = Column(String, default="pending")  # pending, completed, failed
    payment_amount_aed = Column(Float, default=10.0)

class DocumentVerificationLog(Base):
    __tablename__ = "document_verification_logs"
    
    id = Column(String, primary_key=True, index=True)
    tenant_id = Column(String, index=True)
    document_type = Column(String)  # employment, bank_statement, id
    ocr_confidence = Column(Float)  # 0-1 scale
    verification_result = Column(String)  # verified, failed, manual_review
    extracted_data = Column(JSON)
    verification_timestamp = Column(DateTime, default=datetime.utcnow)

async def init_db():
    """Initialize database tables"""
    async def _init():
        Base.metadata.create_all(bind=engine)
    
    await asyncio.get_event_loop().run_in_executor(None, _init)

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()