"""
CrewAI Framework Main Module
Professional-grade multi-agent system using CrewAI
"""

from frameworks.crewai.crews.job_crew import JobApplicationCrew, job_application_crew
from frameworks.crewai.agents.job_agents import (
    create_job_researcher,
    create_resume_optimizer,
    create_cover_letter_specialist, 
    create_application_strategist
)
from frameworks.crewai.tools.job_tools import (
    job_search_tool,
    resume_analysis_tool,
    company_research_tool, 
    salary_research_tool
)

# Export main components for easy import
__all__ = [
    'JobApplicationCrew',
    'job_application_crew',
    'create_job_researcher',
    'create_resume_optimizer', 
    'create_cover_letter_specialist',
    'create_application_strategist',
    'job_search_tool',
    'resume_analysis_tool',
    'company_research_tool',
    'salary_research_tool'
]


async def process_job_application(**kwargs):
    """
    Main entry point for CrewAI job application processing
    
    Args:
        job_title: Target job position
        location: Geographic location preference  
        experience_level: Experience level (entry/mid/senior)
        resume_content: Current resume content
        company_name: Specific target company (optional)
        candidate_summary: Brief candidate background
        additional_requirements: Any specific requirements
        
    Returns:
        Complete job application workflow results
    """
    return await job_application_crew.process_application(**kwargs)


def get_crewai_status():
    """Get current CrewAI system status and configuration"""
    return job_application_crew.get_crew_status()


# Quick test function for development
async def quick_test():
    """Quick test of CrewAI system functionality"""
    test_inputs = {
        "job_title": "AI Engineer",
        "location": "San Francisco", 
        "experience_level": "Senior",
        "resume_content": "Experienced AI engineer with 5+ years in Python, ML, and distributed systems",
        "candidate_summary": "Senior AI engineer passionate about building scalable ML systems"
    }
    
    result = await process_job_application(**test_inputs)
    return result