"""
CrewAI Tasks - Structured task definitions for job application workflow
"""

from crewai import Task


def create_job_research_task() -> Task:
    """Task for comprehensive job market research"""
    return Task(
        description="""
        Conduct comprehensive job market research for the specified role and location:
        
        **Primary Objectives:**
        - Search for {job_title} positions in {location}
        - Analyze market demand and competition levels
        - Research salary ranges and compensation packages
        - Identify key skills and requirements trending in the market
        - Find top companies actively hiring for this role
        
        **Deliverables:**
        - List of 10+ high-quality job opportunities
        - Market analysis with demand/supply insights
        - Salary benchmarking data
        - Skills gap analysis and trending requirements
        - Company priority list with hiring insights
        
        **Experience Level:** {experience_level}
        **Additional Requirements:** {additional_requirements}
        """,
        expected_output="""
        Comprehensive job market report containing:
        1. Executive summary of market conditions
        2. Top 10 job opportunities with detailed analysis
        3. Salary range analysis with percentile breakdowns
        4. Required vs. nice-to-have skills matrix
        5. Company research with culture and hiring insights
        6. Market positioning and competitive analysis
        """
    )


def create_resume_optimization_task() -> Task:
    """Task for resume analysis and optimization"""
    return Task(
        description="""
        Analyze and optimize the provided resume for maximum ATS compatibility and impact:
        
        **Current Resume Content:**
        {resume_content}
        
        **Target Role:** {job_title}
        **Target Companies:** Based on job research findings
        
        **Optimization Requirements:**
        - Perform comprehensive ATS compatibility analysis
        - Identify missing keywords and skills gaps
        - Suggest content improvements for better impact
        - Optimize formatting for both ATS and human readers
        - Align experience descriptions with target role requirements
        - Enhance quantifiable achievements and business impact
        
        **Focus Areas:**
        - Technical skills alignment
        - Experience relevance and positioning  
        - Achievement quantification and business impact
        - ATS parsing optimization
        - Industry-specific keyword integration
        """,
        expected_output="""
        Complete resume optimization report including:
        1. ATS compatibility score with detailed breakdown
        2. Before/after keyword analysis
        3. Specific content recommendations with examples
        4. Formatting guidelines for optimal parsing
        5. Skills gap analysis with learning recommendations
        6. Optimized resume sections with improved descriptions
        """
    )


def create_cover_letter_task() -> Task:
    """Task for personalized cover letter creation"""
    return Task(
        description="""
        Create a compelling, personalized cover letter for the target application:
        
        **Target Position:** {job_title} at {company_name}
        **Candidate Background:** {candidate_summary}
        
        **Research Requirements:**
        - Deep dive into company culture, values, and recent developments
        - Analyze job requirements and company priorities
        - Identify key pain points the role is meant to address
        - Research hiring manager and team background if possible
        
        **Content Requirements:**
        - Personalized opening that demonstrates company knowledge
        - Clear value proposition aligned with company needs
        - Specific examples demonstrating relevant achievements
        - Cultural fit indicators and shared values
        - Compelling closing with clear next steps
        
        **Tone:** Professional yet personable, confident but not arrogant
        **Length:** 250-400 words optimized for readability
        """,
        expected_output="""
        Professional cover letter package including:
        1. Personalized cover letter (250-400 words)
        2. Company research summary used for personalization
        3. Key messaging strategy and value propositions
        4. Alternative opening/closing options
        5. Follow-up email template for post-application outreach
        """
    )


def create_application_strategy_task() -> Task:
    """Task for coordinating overall application strategy"""
    return Task(
        description="""
        Coordinate and optimize the complete job application strategy:
        
        **Integration Requirements:**
        - Review all previous research, resume optimization, and cover letter work
        - Ensure consistency across all application materials
        - Identify any gaps or inconsistencies that need addressing
        - Develop timing and submission strategy
        
        **Strategic Analysis:**
        - Prioritize target companies based on fit and opportunity
        - Recommend application timing and follow-up schedule
        - Suggest networking and referral opportunities
        - Create interview preparation roadmap
        
        **Quality Assurance:**
        - Cross-check all materials for consistency and accuracy
        - Verify alignment between resume, cover letter, and target roles
        - Ensure all company-specific customizations are appropriate
        - Validate technical accuracy of all claims and descriptions
        """,
        expected_output="""
        Comprehensive application strategy including:
        1. Executive summary of recommended approach
        2. Prioritized company and role target list
        3. Application timeline with optimal submission windows
        4. Quality checklist for all materials
        5. Interview preparation roadmap with key talking points
        6. Follow-up and networking strategy
        7. Success metrics and tracking recommendations
        """
    )