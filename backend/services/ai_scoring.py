# AI-powered tenant scoring and verification

import logging
from typing import Dict, Tuple
from datetime import datetime
from database import Tenant

logger = logging.getLogger(__name__)

def calculate_verification_score(tenant: Tenant) -> float:
    """Calculate comprehensive verification score (0-10 scale)"""
    
    score = 0.0
    max_score = 10.0
    
    # Employment verification (30% weight)
    employment_score = 0.0
    if tenant.employment_letter_verified:
        employment_score = 3.0
        if tenant.employment_status == "employed":
            employment_score += 0.5
        elif tenant.employment_status == "self-employed":
            employment_score += 0.3
    
    # Income verification (25% weight)
    income_score = 0.0
    if tenant.bank_statement_verified and tenant.monthly_income > 0:
        income_score = 2.5
        # Bonus for higher income
        if tenant.monthly_income >= 10000:  # AED
            income_score += 0.5
        elif tenant.monthly_income >= 5000:
            income_score += 0.3
    
    # Document verification (25% weight)
    document_score = 0.0
    if tenant.id_verified:
        document_score = 2.5
    
    # Profile completeness (20% weight)
    profile_score = 0.0
    completeness_factors = [
        tenant.name is not None,
        tenant.nationality is not None,
        tenant.phone is not None,
        tenant.employment_status is not None,
        tenant.monthly_income > 0
    ]
    profile_score = (sum(completeness_factors) / len(completeness_factors)) * 2.0
    
    total_score = employment_score + income_score + document_score + profile_score
    
    # Ensure score is within bounds
    final_score = min(max_score, max(0.0, total_score))
    
    logger.info(f"Calculated verification score for tenant {tenant.id}: {final_score}")
    return round(final_score, 2)

def calculate_risk_assessment(tenant: Tenant) -> Dict:
    """Calculate detailed risk assessment"""
    
    verification_score = calculate_verification_score(tenant)
    
    # Risk level determination
    if verification_score >= 8.0:
        risk_level = "low"
        recommendation = "Approved - Excellent tenant profile"
    elif verification_score >= 6.0:
        risk_level = "medium"
        recommendation = "Conditional approval - Good tenant profile"
    elif verification_score >= 4.0:
        risk_level = "medium"
        recommendation = "Review required - Average tenant profile"
    else:
        risk_level = "high"
        recommendation = "Not recommended - Incomplete or poor profile"
    
    # Detailed scoring breakdown
    employment_score = 3.0 if tenant.employment_letter_verified else 0.0
    income_score = 2.5 if tenant.bank_statement_verified else 0.0
    document_score = 2.5 if tenant.id_verified else 0.0
    
    return {
        "tenant_email": tenant.email,
        "risk_score": verification_score,
        "employment_score": employment_score,
        "income_score": income_score,
        "document_score": document_score,
        "risk_level": risk_level,
        "recommendation": recommendation,
        "assessment_date": datetime.utcnow().isoformat(),
        "factors": {
            "employment_verified": tenant.employment_letter_verified,
            "income_verified": tenant.bank_statement_verified,
            "documents_verified": tenant.id_verified,
            "profile_complete": all([
                tenant.name,
                tenant.nationality,
                tenant.phone,
                tenant.employment_status,
                tenant.monthly_income > 0
            ])
        }
    }

def get_improvement_suggestions(tenant: Tenant) -> list:
    """Get suggestions for improving verification score"""
    
    suggestions = []
    
    if not tenant.employment_letter_verified:
        suggestions.append("Upload and verify employment letter")
    
    if not tenant.bank_statement_verified:
        suggestions.append("Upload and verify bank statement")
    
    if not tenant.id_verified:
        suggestions.append("Upload and verify ID document")
    
    if not tenant.employer_name:
        suggestions.append("Add employer information")
    
    if not tenant.job_title:
        suggestions.append("Add job title information")
    
    return suggestions