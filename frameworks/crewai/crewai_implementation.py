"""
CrewAI Implementation of Job Market Intelligence System
This showcases knowledge of modern agent frameworks alongside custom implementation
"""

from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
from typing import Dict, Any, List
import asyncio
from config.settings import settings
import json
import os


@tool
def job_search_tool(job_title: str, location: str = "", experience: str = "") -> str:
    """Search for jobs across multiple platforms with given criteria"""
    # This would integrate with your existing scrapers
    mock_results = {
        "jobs_found": 45,
        "platforms": ["Indeed", "LinkedIn", "Glassdoor"],
        "sample_jobs": [
            {
                "title": f"{job_title}",
                "company": "TechCorp Inc",
                "location": location or "Remote",
                "salary": "$80,000 - $120,000",
                "requirements": ["Python", "FastAPI", "AI/ML"]
            }
        ]
    }
    return json.dumps(mock_results, indent=2)


@tool
def resume_analysis_tool(resume_content: str) -> str:
    """Analyze resume content and provide optimization suggestions"""
    mock_analysis = {
        "ats_score": 78,
        "missing_keywords": ["Python", "FastAPI", "Docker"],
        "suggestions": [
            "Add more technical keywords",
            "Use bullet points for experience",
            "Include quantifiable achievements"
        ]
    }
    return json.dumps(mock_analysis, indent=2)


@tool
def company_research_tool(company_name: str) -> str:
    """Research company information for personalized applications"""
    mock_research = {
        "company": company_name,
        "industry": "Technology",
        "size": "500-1000 employees",
        "recent_news": ["Secured $50M Series B", "Launched new AI product"],
        "values": ["Innovation", "Customer-first", "Data-driven"]
    }
    return json.dumps(mock_research, indent=2)


from frameworks.crewai.config.gemini_llm import gemini_llm

class CrewAIJobIntelligenceSystem:
    """CrewAI-powered job intelligence system"""
    
    def __init__(self):
        self.tools = [
            job_search_tool,
            resume_analysis_tool, 
            company_research_tool
        ]
        self.setup_agents()
        self.setup_crew()
    
    def setup_agents(self):
        """Create specialized agents using CrewAI, all using Gemini LLM"""
        # Job Market Researcher
        self.job_researcher = Agent(
            role="Job Market Analyst",
            goal="Find and analyze relevant job opportunities in the market",
            backstory="""You are an expert job market analyst with deep knowledge of 
            employment trends, salary benchmarks, and industry demands. You excel at 
            finding hidden opportunities and analyzing market conditions.""",
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            max_iter=3,
            llm=gemini_llm
        )
        # Resume Optimization Specialist
        self.resume_optimizer = Agent(
            role="Resume Optimization Expert",
            goal="Analyze and optimize resumes for maximum ATS compatibility and impact",
            backstory="""You are a seasoned HR professional and resume writer with 
            expertise in ATS systems, keyword optimization, and modern hiring practices. 
            You know exactly what recruiters and hiring systems look for.""",
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            max_iter=3,
            llm=gemini_llm
        )
        # Cover Letter Specialist  
        self.cover_letter_writer = Agent(
            role="Cover Letter Specialist",
            goal="Create compelling, personalized cover letters that stand out",
            backstory="""You are a professional writer specializing in career communications. 
            You excel at crafting personalized, engaging cover letters that highlight 
            candidate strengths and company alignment.""",
            tools=self.tools,
            verbose=True,
            allow_delegation=False,
            max_iter=3,
            llm=gemini_llm
        )
        # Application Strategist
        self.application_strategist = Agent(
            role="Application Strategy Coordinator", 
            goal="Coordinate the overall job application strategy for maximum success",
            backstory="""You are a career coach and application strategist who understands 
            the complete job search process. You excel at coordinating efforts and 
            ensuring all application materials work together effectively.""",
            tools=self.tools,
            verbose=True,
            allow_delegation=True,
            max_iter=5,
            llm=gemini_llm
        )

    def setup_crew(self):
        """Setup the CrewAI crew with tasks and process"""
        
        # Define tasks for each agent
        self.job_search_task = Task(
            description="""Search for job opportunities matching the given criteria:
            - Job title: {job_title}
            - Location: {location} 
            - Experience level: {experience_level}
            
            Analyze the market conditions, salary ranges, and key requirements.
            Provide a comprehensive report with the best opportunities.""",
            agent=self.job_researcher,
            expected_output="Detailed job market analysis with specific opportunities"
        )
        
        self.resume_optimization_task = Task(
            description="""Analyze the provided resume content and optimize it for the 
            target job market. Consider:
            - ATS compatibility
            - Keyword optimization  
            - Industry-specific requirements
            - Modern resume best practices
            
            Resume content: {resume_content}""",
            agent=self.resume_optimizer,
            expected_output="Optimized resume with specific improvement recommendations"
        )
        
        self.cover_letter_task = Task(
            description="""Create a personalized cover letter for the target position.
            Research the company and role to create compelling, customized content.
            
            Target job: {job_title} at {company_name}
            Candidate background: {candidate_summary}""",
            agent=self.cover_letter_writer,
            expected_output="Professional, personalized cover letter"
        )
        
        self.strategy_coordination_task = Task(
            description="""Coordinate the overall application strategy by reviewing all 
            previous work and providing a comprehensive application plan. Ensure all 
            materials work together effectively.""",
            agent=self.application_strategist,
            expected_output="Complete application strategy with coordinated materials"
        )
        
        # Create the crew
        self.crew = Crew(
            agents=[
                self.job_researcher,
                self.resume_optimizer, 
                self.cover_letter_writer,
                self.application_strategist
            ],
            tasks=[
                self.job_search_task,
                self.resume_optimization_task,
                self.cover_letter_task,
                self.strategy_coordination_task
            ],
            process=Process.sequential,
            verbose=True,
            memory=True,
            cache=True,
            max_rpm=10,
            llm=gemini_llm
        )

    async def process_job_application(self, 
                                    job_title: str,
                                    location: str = "",
                                    experience_level: str = "mid-level",
                                    resume_content: str = "",
                                    company_name: str = "",
                                    candidate_summary: str = "") -> Dict[str, Any]:
        """Process complete job application workflow using CrewAI"""
        
        try:
            # Prepare inputs for the crew
            inputs = {
                'job_title': job_title,
                'location': location,
                'experience_level': experience_level,
                'resume_content': resume_content,
                'company_name': company_name,
                'candidate_summary': candidate_summary
            }
            
            # Execute the crew workflow
            result = await asyncio.to_thread(self.crew.kickoff, inputs)
            
            return {
                "success": True,
                "framework": "CrewAI",
                "result": str(result),
                "agents_used": [agent.role for agent in self.crew.agents],
                "tasks_completed": len(self.crew.tasks),
                "process_type": "sequential_multi_agent"
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "framework": "CrewAI"
            }

    def get_crew_status(self) -> Dict[str, Any]:
        """Get current status of the CrewAI system"""
        return {
            "framework": "CrewAI",
            "agents_count": len(self.crew.agents),
            "tools_available": len(self.tools),
            "process_type": self.crew.process.value,
            "memory_enabled": self.crew.memory,
            "cache_enabled": self.crew.cache,
            "agents": [
                {
                    "role": agent.role,
                    "goal": agent.goal,
                    "tools_count": len(agent.tools) if agent.tools else 0
                }
                for agent in self.crew.agents
            ]
        }


# Global CrewAI instance
crewai_system = CrewAIJobIntelligenceSystem()


async def compare_frameworks(job_title: str, resume_content: str = "Sample resume") -> Dict[str, Any]:
    """Compare Custom vs CrewAI implementations"""
    
    # Import custom agents for comparison
    from agents.job_intelligence.agent import JobIntelligenceAgent
    from agents.resume_optimizer.agent import ResumeOptimizerAgent
    
    results = {}
    
    # Test Custom Implementation
    try:
        custom_job_agent = JobIntelligenceAgent()
        await custom_job_agent.initialize()
        
        custom_result = await custom_job_agent.analyze_market(
            job_title=job_title,
            location="Remote"
        )
        
        results["custom_framework"] = {
            "success": True,
            "framework": "Custom Implementation",
            "agents": ["JobIntelligenceAgent", "ResumeOptimizerAgent", "CoverLetterAgent", "ATSOptimizerAgent"],
            "architecture": "Lightweight custom base classes",
            "result_type": type(custom_result).__name__
        }
    except Exception as e:
        results["custom_framework"] = {
            "success": False,
            "error": str(e),
            "framework": "Custom Implementation"
        }
    
    # Test CrewAI Implementation  
    try:
        crewai_result = await crewai_system.process_job_application(
            job_title=job_title,
            resume_content=resume_content,
            candidate_summary="Experienced developer"
        )
        results["crewai_framework"] = crewai_result
    except Exception as e:
        results["crewai_framework"] = {
            "success": False,
            "error": str(e),
            "framework": "CrewAI"
        }
    
    # Framework Comparison
    results["comparison"] = {
        "custom_benefits": [
            "Lightweight and fast",
            "Full control over implementation", 
            "Minimal dependencies",
            "Optimized for specific use case"
        ],
        "crewai_benefits": [
            "Industry-standard framework",
            "Built-in collaboration patterns",
            "Extensive tooling ecosystem",
            "Proven multi-agent workflows"
        ],
        "recommendation": "Both approaches demonstrate different aspects of AI agent architecture knowledge"
    }
    
    return results


if __name__ == "__main__":
    # Example usage
    async def main():
        # Test CrewAI system
        result = await crewai_system.process_job_application(
            job_title="AI Engineer", 
            location="San Francisco",
            resume_content="Experienced Python developer with AI background"
        )
        
        print("CrewAI Result:")
        print(json.dumps(result, indent=2))
        
        # Compare frameworks
        comparison = await compare_frameworks("Software Engineer")
        print("\nFramework Comparison:")
        print(json.dumps(comparison, indent=2))
    
    asyncio.run(main())