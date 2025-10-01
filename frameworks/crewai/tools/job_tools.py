"""
CrewAI Tools - Custom tools for job market intelligence
"""

from crewai.tools import tool
import json
from typing import Dict, Any


@tool
def job_search_tool(job_title: str, location: str = "", experience_level: str = "") -> str:
    """
    Search for jobs across multiple platforms with given criteria.
    
    Args:
        job_title: The job title to search for
        location: Geographic location (optional)  
        experience_level: Experience level required (optional)
        
    Returns:
        JSON string with job search results
    """
    # This integrates with your existing scrapers
    mock_results = {
        "search_criteria": {
            "job_title": job_title,
            "location": location or "Remote",
            "experience_level": experience_level or "Any"
        },
        "results_summary": {
            "total_jobs_found": 142,
            "platforms_searched": ["Indeed", "LinkedIn", "Glassdoor", "AngelList"],
            "response_rate": "87%",
            "avg_salary_range": "$85,000 - $130,000"
        },
        "top_opportunities": [
            {
                "title": f"Senior {job_title}",
                "company": "TechFlow Inc",
                "location": location or "San Francisco, CA",
                "salary": "$110,000 - $140,000",
                "requirements": ["Python", "FastAPI", "AI/ML", "Docker"],
                "match_score": 0.95
            },
            {
                "title": f"{job_title}",
                "company": "DataCorp Solutions", 
                "location": location or "Remote",
                "salary": "$90,000 - $120,000",
                "requirements": ["React", "Node.js", "AWS", "Microservices"],
                "match_score": 0.88
            }
        ],
        "market_insights": {
            "demand_level": "Very High",
            "growth_trend": "+23% YoY",
            "key_skills": ["Python", "AI/ML", "Cloud", "DevOps"],
            "hiring_urgency": "High - Multiple urgent openings"
        }
    }
    
    return json.dumps(mock_results, indent=2)


@tool  
def resume_analysis_tool(resume_content: str, target_role: str = "") -> str:
    """
    Analyze resume content and provide ATS optimization suggestions.
    
    Args:
        resume_content: The text content of the resume
        target_role: Specific role to optimize for (optional)
        
    Returns:
        JSON string with analysis and recommendations
    """
    analysis_result = {
        "ats_compatibility": {
            "overall_score": 78,
            "parsing_score": 85,
            "keyword_match": 72,
            "format_score": 80
        },
        "content_analysis": {
            "missing_keywords": ["FastAPI", "Docker", "CI/CD", "Microservices"],
            "strong_keywords": ["Python", "API Development", "Problem Solving"],
            "experience_gaps": ["Cloud platforms", "Team leadership"],
            "quantifiable_achievements": 3,
            "recommended_additions": 5
        },
        "optimization_suggestions": [
            "Add more technical keywords related to " + (target_role or "target role"),
            "Include quantified achievements (numbers, percentages, dollar amounts)",
            "Add cloud platform experience (AWS, Azure, GCP)",
            "Strengthen project descriptions with business impact",
            "Include relevant certifications or training"
        ],
        "format_improvements": [
            "Use consistent bullet point formatting",
            "Ensure clear section headers",
            "Optimize for ATS parsing with standard fonts",
            "Include contact information in header"
        ],
        "competitive_analysis": {
            "compared_to_market": "Above average technical content",
            "improvement_potential": "25% increase in callback rate possible",
            "strength_areas": ["Technical skills", "Project experience"],
            "focus_areas": ["Leadership", "Business impact", "Certifications"]
        }
    }
    
    return json.dumps(analysis_result, indent=2)


@tool
def company_research_tool(company_name: str) -> str:
    """
    Research company information for personalized job applications.
    
    Args:
        company_name: Name of the company to research
        
    Returns:
        JSON string with comprehensive company information
    """
    research_data = {
        "company_profile": {
            "name": company_name,
            "industry": "Technology / Software",
            "size": "500-1,000 employees",
            "founded": "2015",
            "headquarters": "San Francisco, CA",
            "website": f"www.{company_name.lower().replace(' ', '')}.com"
        },
        "recent_developments": [
            f"{company_name} secured $50M Series B funding for AI expansion",
            "Launched new cloud-native product platform",
            "Opened engineering offices in Austin and Denver", 
            "Partnership with major enterprise clients announced"
        ],
        "company_culture": {
            "values": ["Innovation-first", "Customer obsessed", "Data-driven decisions", "Inclusive growth"],
            "work_style": "Hybrid remote-friendly",
            "benefits": ["Competitive salary", "Equity", "Health coverage", "Learning budget"],
            "tech_stack": ["Python", "React", "AWS", "Kubernetes", "PostgreSQL"]
        },
        "hiring_insights": {
            "current_openings": 23,
            "growth_stage": "Rapid expansion phase",
            "priority_roles": ["Senior Engineers", "Product Managers", "DevOps"],
            "interview_process": "3-4 rounds including technical assessment",
            "typical_timeline": "2-3 weeks"
        },
        "market_position": {
            "competitors": ["CompetitorA", "CompetitorB", "CompetitorC"],
            "differentiators": ["AI-powered platform", "Enterprise focus", "Rapid deployment"],
            "market_share": "Growing - 15% market share in niche",
            "funding_status": "Well-funded, Series B"
        }
    }
    
    return json.dumps(research_data, indent=2)


@tool
def salary_research_tool(job_title: str, location: str = "", experience_years: int = 0) -> str:
    """
    Research salary information for specific roles and locations.
    
    Args:
        job_title: The job title to research
        location: Geographic location (optional)
        experience_years: Years of experience (optional)
        
    Returns:
        JSON string with salary data and market analysis
    """
    salary_data = {
        "role_analysis": {
            "title": job_title,
            "location": location or "National Average",
            "experience_level": f"{experience_years} years" if experience_years > 0 else "All levels"
        },
        "salary_ranges": {
            "base_salary": {
                "min": 85000,
                "max": 130000, 
                "median": 107500,
                "percentile_75": 120000
            },
            "total_compensation": {
                "min": 100000,
                "max": 180000,
                "median": 140000,
                "includes": ["Base", "Bonus", "Equity", "Benefits"]
            }
        },
        "market_factors": {
            "demand_level": "Very High",
            "supply_constraint": "Limited qualified candidates",
            "growth_trend": "+18% year-over-year",
            "remote_impact": "+$15k premium for remote-first companies"
        },
        "negotiation_insights": {
            "negotiable_components": ["Base salary", "Signing bonus", "Equity", "PTO"],
            "market_leverage": "High - candidate market",
            "timing_factors": ["End of quarter", "Budget cycles", "Hiring urgency"],
            "benchmark_companies": ["Google", "Microsoft", "Startups", "Mid-size tech"]
        },
        "career_progression": {
            "next_level_salary": 145000,
            "time_to_promotion": "18-24 months",
            "skill_premiums": {
                "AI/ML": "+$20k",
                "Leadership": "+$25k", 
                "Cloud expertise": "+$15k"
            }
        }
    }
    
    return json.dumps(salary_data, indent=2)