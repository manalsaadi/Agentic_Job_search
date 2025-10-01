"""Models package initialization"""

from .job_models import (
    JobListing,
    JobMarketAnalysis,
    CompanyProfile,
    JobSearchFilters,
    JobSearchQuery
)

from .resume_models import (
    ResumeSection,
    ResumeAnalysis,
    OptimizationSuggestion,
    ResumeOptimization,
    KeywordAnalysis,
    ATSCompatibilityScore,
    ResumeTemplate
)

__all__ = [
    # Job models
    "JobListing",
    "JobMarketAnalysis",
    "CompanyProfile",
    "JobSearchFilters",
    "JobSearchQuery",
    
    # Resume models
    "ResumeSection",
    "ResumeAnalysis",
    "OptimizationSuggestion",
    "ResumeOptimization",
    "KeywordAnalysis",
    "ATSCompatibilityScore",
    "ResumeTemplate"
]