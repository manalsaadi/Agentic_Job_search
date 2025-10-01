"""ATS Optimizer Domain Models"""

from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum


class CompatibilityLevel(Enum):
    """ATS compatibility levels"""
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"


class ATSRecommendation(BaseModel):
    """Individual ATS optimization recommendation"""
    category: str = Field(..., description="Recommendation category")
    priority: str = Field(..., description="Priority level (high, medium, low)")
    issue: str = Field(..., description="Identified issue")
    recommendation: str = Field(..., description="Specific recommendation")
    impact: str = Field(..., description="Expected impact of implementing recommendation")


class ATSAnalysis(BaseModel):
    """Complete ATS compatibility analysis result"""
    overall_score: int = Field(..., ge=0, le=100, description="Overall ATS compatibility score")
    compatibility_level: CompatibilityLevel = Field(..., description="Compatibility level assessment")
    compatibility_results: Dict[str, Any] = Field(..., description="Detailed compatibility check results")
    recommendations: List[ATSRecommendation] = Field(
        default_factory=list,
        description="Optimization recommendations"
    )
    industry_insights: Optional[Dict[str, Any]] = Field(
        None,
        description="Industry-specific analysis insights"
    )
    analysis_metadata: Dict[str, Any] = Field(
        default_factory=dict,
        description="Analysis process metadata"
    )
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }