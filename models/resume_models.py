"""Data models for resume optimization"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class ResumeSection(BaseModel):
    """Model for a resume section"""
    
    name: str  # "experience", "education", "skills", etc.
    content: str
    line_start: Optional[int] = None
    line_end: Optional[int] = None
    keywords: Optional[List[str]] = None
    
    
class ResumeAnalysis(BaseModel):
    """Model for resume analysis results"""
    
    overall_score: float = Field(..., ge=0, le=100)
    sections: List[ResumeSection]
    
    # Content analysis
    keyword_density: float
    action_verbs_count: int
    quantifiable_achievements: int
    
    # Structure analysis
    has_professional_summary: bool
    has_contact_info: bool
    has_work_experience: bool
    has_education: bool
    has_skills_section: bool
    
    # ATS compatibility
    ats_score: float = Field(..., ge=0, le=100)
    formatting_issues: List[str]
    
    # Improvement areas
    strengths: List[str]
    weaknesses: List[str]
    
    
class OptimizationSuggestion(BaseModel):
    """Model for resume optimization suggestions"""
    
    section: str
    type: str  # "add", "remove", "modify", "restructure"
    priority: str  # "high", "medium", "low"
    description: str
    original_text: Optional[str] = None
    suggested_text: Optional[str] = None
    reason: str
    impact_score: float = Field(..., ge=0, le=10)
    
    
class ResumeOptimization(BaseModel):
    """Model for complete resume optimization results"""
    
    original_analysis: ResumeAnalysis
    target_keywords: List[str]
    keyword_match_score: Dict[str, Any]
    
    suggestions: List[OptimizationSuggestion]
    optimized_content: str
    
    # Performance metrics
    improvement_score: float = Field(..., ge=-100, le=100)
    keyword_improvement: Dict[str, Any]
    ats_improvement: float
    
    optimization_timestamp: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class KeywordAnalysis(BaseModel):
    """Model for keyword analysis"""
    
    matched_keywords: List[str]
    missing_keywords: List[str]
    keyword_density: Dict[str, float]
    match_percentage: float = Field(..., ge=0, le=100)
    over_optimized_keywords: List[str]  # Keywords used too frequently
    
    
class ATSCompatibilityScore(BaseModel):
    """Model for ATS compatibility assessment"""
    
    overall_score: float = Field(..., ge=0, le=100)
    
    # File format scores
    format_score: float = Field(..., ge=0, le=100)
    
    # Content scores
    structure_score: float = Field(..., ge=0, le=100)
    keyword_score: float = Field(..., ge=0, le=100)
    formatting_score: float = Field(..., ge=0, le=100)
    
    # Detailed analysis
    issues: List[str]
    recommendations: List[str]
    
    # Pass/fail prediction
    likely_to_pass: bool
    confidence: float = Field(..., ge=0, le=1)
    
    
class ResumeTemplate(BaseModel):
    """Model for resume templates"""
    
    name: str
    description: str
    template_type: str  # "chronological", "functional", "combination"
    industry_focus: Optional[str] = None
    experience_level: Optional[str] = None
    
    sections: List[str]  # Ordered list of section names
    formatting_rules: Dict[str, Any]
    
    # Template content
    template_content: str
    placeholder_mappings: Dict[str, str]  # Maps placeholder names to descriptions