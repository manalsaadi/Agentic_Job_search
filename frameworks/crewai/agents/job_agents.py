"""
CrewAI Agents - Specialized AI agents for job market intelligence
"""

from crewai import Agent
from frameworks.crewai.tools.job_tools import (
    job_search_tool,
    resume_analysis_tool, 
    company_research_tool,
    salary_research_tool
)


def create_job_researcher(llm) -> Agent:
    """Create a job market research specialist agent"""
    return Agent(
        role="Senior Job Market Analyst",
        goal="Find and analyze the most relevant and high-quality job opportunities in the market",
        backstory="""You are a seasoned job market analyst with 10+ years of experience 
        in talent acquisition and market research. You have deep insights into hiring trends, 
        salary benchmarks, and what makes candidates stand out. You excel at finding hidden 
        opportunities and understanding what companies really want in their ideal candidates.""",
        
        tools=[job_search_tool, salary_research_tool, company_research_tool],
        
        verbose=True,
        allow_delegation=False,
        max_iter=3,
        memory=True,
        llm=llm
    )


def create_resume_optimizer(llm) -> Agent:
    """Create a resume optimization expert agent"""
    return Agent(
        role="ATS Resume Optimization Expert", 
        goal="Transform resumes into ATS-friendly, keyword-optimized documents that get past automated screening",
        backstory="""You are a former HR director and professional resume writer who has 
        reviewed over 10,000 resumes and knows exactly what ATS systems and human recruiters 
        look for. You understand the psychology of hiring managers and can craft resumes that 
        tell compelling stories while optimizing for maximum visibility.""",
        
        tools=[resume_analysis_tool, job_search_tool],
        
        verbose=True,
        allow_delegation=False,
        max_iter=3,
        memory=True,
        llm=llm
    )


def create_cover_letter_specialist(llm) -> Agent:
    """Create a cover letter writing specialist agent"""
    return Agent(
        role="Strategic Cover Letter Writer",
        goal="Create personalized, compelling cover letters that showcase candidate-company alignment",
        backstory="""You are a professional communications specialist and career coach who 
        has helped hundreds of candidates land their dream jobs. You excel at researching 
        companies deeply and crafting personalized narratives that resonate with hiring 
        managers and demonstrate clear value alignment.""",
        
        tools=[company_research_tool, job_search_tool],
        
        verbose=True,
        allow_delegation=False, 
        max_iter=3,
        memory=True,
        llm=llm
    )


def create_application_strategist(llm) -> Agent:
    """Create an overall application strategy coordinator"""
    return Agent(
        role="Senior Career Strategy Consultant",
        goal="Coordinate and optimize the entire job application process for maximum success rate",
        backstory="""You are a senior career consultant and former tech recruiter who 
        understands the complete hiring process from both sides. You excel at coordinating 
        multiple elements of job applications, timing submissions strategically, and ensuring 
        all materials work together to present a cohesive, compelling candidate profile.""",
        
        tools=[job_search_tool, company_research_tool, salary_research_tool],
        
        verbose=True,
        allow_delegation=True,  # This agent can coordinate with others
        max_iter=5,
        memory=True,
        llm=llm
    )