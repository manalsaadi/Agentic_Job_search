"""Data models for job-related entities"""

from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field


class JobListing(BaseModel):
    """Model for a job listing"""
    
    id: Optional[str] = None
    title: str
    company: str
    location: Optional[str] = None
    description: Optional[str] = None
    requirements: Optional[List[str]] = None
    salary: Optional[float] = None
    salary_range: Optional[Dict[str, float]] = None  # {"min": 50000, "max": 80000}
    employment_type: Optional[str] = None  # "full-time", "part-time", "contract", etc.
    experience_level: Optional[str] = None  # "entry", "mid", "senior", "executive"
    is_remote: bool = False
    posted_date: Optional[datetime] = None
    deadline_date: Optional[datetime] = None
    job_url: Optional[str] = None
    company_url: Optional[str] = None
    source: Optional[str] = None  # "linkedin", "indeed", etc.
    scraped_at: Optional[datetime] = None
    tags: Optional[List[str]] = None
    benefits: Optional[List[str]] = None
    company_size: Optional[str] = None
    industry: Optional[str] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class JobMarketAnalysis(BaseModel):
    """Model for job market analysis results"""
    
    position: str
    location: Optional[str] = None
    total_jobs: int
    analysis_timestamp: datetime
    
    # Salary analysis
    salary_statistics: Optional[Dict[str, float]] = None
    
    # Company analysis
    top_companies: Optional[List[tuple]] = None
    
    # Skills analysis
    top_technical_skills: Optional[List[str]] = None
    top_soft_skills: Optional[List[str]] = None
    emerging_skills: Optional[List[str]] = None
    
    # Market trends
    remote_percentage: Optional[float] = None
    experience_distribution: Optional[Dict[str, int]] = None
    employment_type_distribution: Optional[Dict[str, int]] = None
    
    # Recommendations
    recommendations: Optional[List[str]] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }


class CompanyProfile(BaseModel):
    """Model for company information"""
    
    name: str
    website: Optional[str] = None
    description: Optional[str] = None
    size: Optional[str] = None  # "1-50", "51-200", etc.
    industry: Optional[str] = None
    location: Optional[str] = None
    founded: Optional[int] = None
    rating: Optional[float] = None
    reviews_count: Optional[int] = None
    glassdoor_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    careers_page: Optional[str] = None
    benefits: Optional[List[str]] = None
    culture_tags: Optional[List[str]] = None
    
    
class JobSearchFilters(BaseModel):
    """Model for job search filters"""
    
    location: Optional[str] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    employment_type: Optional[List[str]] = None
    experience_level: Optional[List[str]] = None
    is_remote: Optional[bool] = None
    company_size: Optional[List[str]] = None
    industry: Optional[List[str]] = None
    posted_within_days: Optional[int] = None
    keywords_include: Optional[List[str]] = None
    keywords_exclude: Optional[List[str]] = None
    
    
class JobSearchQuery(BaseModel):
    """Model for job search queries"""
    
    query: str = Field(..., description="Job search query")
    location: Optional[str] = None
    company: Optional[str] = None
    limit: int = Field(default=50, ge=1, le=1000)
    sources: Optional[List[str]] = None
    filters: Optional[JobSearchFilters] = None