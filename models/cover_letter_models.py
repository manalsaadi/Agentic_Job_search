"""Cover Letter Domain Models"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime


class PersonalizationInsight(BaseModel):
    """Represents a personalization opportunity for cover letter"""
    type: str = Field(..., description="Type of insight (skill_match, experience_highlight, etc.)")
    content: str = Field(..., description="Insight content or suggestion")
    priority_score: int = Field(..., ge=0, le=100, description="Priority score (0-100)")
    section: str = Field(..., description="Target section for this insight")


class CoverLetter(BaseModel):
    """Complete cover letter generation result"""
    content: str = Field(..., description="Generated cover letter content")
    applicant_profile: Dict[str, Any] = Field(..., description="Extracted applicant profile")
    job_analysis: Dict[str, Any] = Field(..., description="Job posting analysis results")
    company_insights: Dict[str, Any] = Field(..., description="Company research insights")
    personalization_insights: List[PersonalizationInsight] = Field(
        default_factory=list, 
        description="Personalization opportunities identified"
    )
    generation_metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Generation process metadata"
    )
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }