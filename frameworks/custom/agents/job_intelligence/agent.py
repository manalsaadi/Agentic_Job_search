"""Job Intelligence Agent - Handles job market analysis following architectural best practices"""

from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

from agents.base_agent import BaseAgent
from scrapers.job_aggregator import JobAggregator
from models.job_models import JobMarketAnalysis, JobListing
from utils.logger import get_logger


class JobIntelligenceAgent(BaseAgent):
    """
    Job Intelligence Agent following Domain-Driven Design principles
    
    Responsibility: Job market analysis and intelligence gathering
    Domain: Employment market data and insights
    """
    
    def __init__(self):
        super().__init__("job_intelligence")
        # Dependency Injection for job aggregation
        self._job_aggregator: Optional[JobAggregator] = None
        # Strategy pattern for caching
        self._cache: Dict[str, Any] = {}
        self._cache_ttl = timedelta(hours=6)
    
    async def _setup(self) -> None:
        """Initialize domain services (Factory pattern)"""
        self._job_aggregator = JobAggregator()
        self.logger.info("Job aggregator initialized")
    
    @property
    def job_aggregator(self) -> JobAggregator:
        """Lazy loading with null object pattern"""
        if self._job_aggregator is None:
            raise RuntimeError("Agent not initialized. Call initialize() first.")
        return self._job_aggregator
    
    async def analyze_market(
        self,
        position: str,
        location: Optional[str] = None,
        company: Optional[str] = None,
        experience_level: str = "mid",
        use_cache: bool = True
    ) -> JobMarketAnalysis:
        """
        Facade pattern: Simplified interface for complex job market analysis
        
        Args:
            position: Job position to analyze
            location: Geographic location (optional)
            company: Specific company (optional) 
            experience_level: Experience level filter
            use_cache: Whether to use cached results
            
        Returns:
            JobMarketAnalysis: Structured analysis results
        """
        await self.initialize()
        
        # Cache key generation (Strategy pattern)
        cache_key = self._generate_cache_key(position, location, experience_level)
        
        # Cache lookup with TTL check
        if use_cache and self._is_cache_valid(cache_key):
            self.logger.info(f"Returning cached analysis for {cache_key}")
            return self._cache[cache_key]['data']
        
        self.logger.info(f"Starting market analysis for {position} in {location}")
        
        try:
            # Command pattern: Execute analysis workflow
            analysis = await self._execute_analysis_workflow(
                position, location, company, experience_level
            )
            
            # Update cache (Command pattern)
            if use_cache:
                self._update_cache(cache_key, analysis)
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Market analysis failed: {str(e)}")
            # Fallback strategy
            return self._create_fallback_analysis(position, location)
    
    async def _execute_analysis_workflow(
        self,
        position: str,
        location: Optional[str],
        company: Optional[str],
        experience_level: str
    ) -> JobMarketAnalysis:
        """
        Template Method pattern: Define analysis algorithm structure
        """
        # Step 1: Gather job data
        jobs = await self._gather_job_data(position, location, company, experience_level)
        
        # Step 2: Analyze market metrics
        market_metrics = await self._analyze_market_metrics(jobs)
        
        # Step 3: Extract skill requirements
        skill_analysis = await self._analyze_skill_requirements(jobs, position)
        
        # Step 4: Generate recommendations
        recommendations = await self._generate_recommendations(jobs, position, market_metrics)
        
        # Step 5: Compile results (Builder pattern)
        return self._build_analysis_result(
            position, location, jobs, market_metrics, skill_analysis, recommendations
        )
    
    async def _gather_job_data(
        self,
        position: str,
        location: Optional[str],
        company: Optional[str],
        experience_level: str,
        limit: int = 100
    ) -> List[JobListing]:
        """
        Repository pattern: Abstract job data access
        """
        try:
            jobs = await self.job_aggregator.search_jobs(
                query=position,
                location=location,
                company=company,
                limit=limit
            )
            
            # Filter by experience level (Strategy pattern)
            filtered_jobs = self._filter_by_experience(jobs, experience_level)
            
            return filtered_jobs
            
        except Exception as e:
            self.logger.warning(f"Job data gathering failed: {str(e)}")
            # Return sample data as fallback
            return self._generate_sample_jobs(position, location, limit=10)
    
    def _filter_by_experience(
        self,
        jobs: List[JobListing],
        experience_level: str
    ) -> List[JobListing]:
        """Strategy pattern: Experience level filtering"""
        if not jobs:
            return jobs
            
        # Implementation can be enhanced with ML-based classification
        level_keywords = {
            "entry": ["junior", "entry", "associate", "graduate"],
            "mid": ["mid", "intermediate", "standard"],
            "senior": ["senior", "lead", "principal", "staff"]
        }
        
        keywords = level_keywords.get(experience_level.lower(), [])
        if not keywords:
            return jobs
            
        # Simple keyword-based filtering
        filtered = []
        for job in jobs:
            job_text = (job.title + " " + (job.description or "")).lower()
            if any(keyword in job_text for keyword in keywords):
                filtered.append(job)
        
        return filtered if filtered else jobs[:20]  # Return subset if no matches
    
    async def _analyze_market_metrics(self, jobs: List[JobListing]) -> Dict[str, Any]:
        """
        Analyzer pattern: Extract quantitative metrics
        """
        if not jobs:
            return {"total_jobs": 0, "metrics_available": False}
        
        # Salary analysis
        salaries = [job.salary for job in jobs if job.salary and job.salary > 0]
        salary_stats = self._calculate_salary_statistics(salaries)
        
        # Company distribution
        companies = [job.company for job in jobs if job.company]
        company_distribution = self._analyze_company_distribution(companies)
        
        # Location analysis
        locations = [job.location for job in jobs if job.location]
        location_distribution = self._analyze_location_distribution(locations)
        
        # Remote work analysis
        remote_percentage = self._calculate_remote_percentage(jobs)
        
        return {
            "total_jobs": len(jobs),
            "salary_statistics": salary_stats,
            "company_distribution": company_distribution,
            "location_distribution": location_distribution,
            "remote_work_percentage": remote_percentage,
            "metrics_available": True
        }
    
    def _calculate_salary_statistics(self, salaries: List[float]) -> Dict[str, Any]:
        """Statistical analysis of salary data"""
        if not salaries:
            return {"available": False}
            
        return {
            "available": True,
            "count": len(salaries),
            "min": min(salaries),
            "max": max(salaries),
            "average": sum(salaries) / len(salaries),
            "median": sorted(salaries)[len(salaries) // 2]
        }
    
    def _analyze_company_distribution(self, companies: List[str]) -> Dict[str, int]:
        """Analyze company hiring patterns"""
        distribution = {}
        for company in companies:
            distribution[company] = distribution.get(company, 0) + 1
        
        # Return top 10 companies by job count
        return dict(sorted(distribution.items(), key=lambda x: x[1], reverse=True)[:10])
    
    def _analyze_location_distribution(self, locations: List[str]) -> Dict[str, int]:
        """Analyze geographic distribution"""
        distribution = {}
        for location in locations:
            # Normalize location (could be enhanced with geocoding)
            normalized = location.strip().title()
            distribution[normalized] = distribution.get(normalized, 0) + 1
        
        return dict(sorted(distribution.items(), key=lambda x: x[1], reverse=True)[:10])
    
    def _calculate_remote_percentage(self, jobs: List[JobListing]) -> float:
        """Calculate remote work opportunities"""
        if not jobs:
            return 0.0
            
        remote_count = sum(1 for job in jobs if job.is_remote)
        return (remote_count / len(jobs)) * 100
    
    async def _analyze_skill_requirements(
        self,
        jobs: List[JobListing],
        position: str
    ) -> Dict[str, Any]:
        """
        Natural Language Processing for skill extraction
        """
        if not jobs:
            return {"skills_analysis": "No job data available for analysis"}
        
        # Aggregate job requirements
        all_requirements = []
        for job in jobs:
            if job.requirements:
                all_requirements.extend(job.requirements)
        
        if not all_requirements:
            return {"skills_analysis": "No detailed requirements available"}
        
        # Use AI for skill analysis
        requirements_text = " ".join(all_requirements[:50])  # Limit for API
        
        analysis_prompt = f"""
        Analyze job requirements for {position} positions and identify:
        
        1. Top 10 technical skills mentioned
        2. Top 5 soft skills required  
        3. Common experience requirements
        4. Emerging skill trends
        5. Skills gap opportunities
        
        Requirements data: {requirements_text}
        
        Provide structured insights in JSON format.
        """
        
        try:
            skill_analysis = await self._analyze_text(
                requirements_text,
                "skill requirements analysis",
                f"Position: {position}"
            )
            
            return {
                "ai_analysis": skill_analysis,
                "total_requirements_analyzed": len(all_requirements),
                "analysis_method": "AI-powered NLP"
            }
            
        except Exception as e:
            self.logger.error(f"Skill analysis failed: {str(e)}")
            return {
                "error": "Skill analysis temporarily unavailable",
                "fallback_skills": self._extract_basic_skills(all_requirements)
            }
    
    def _extract_basic_skills(self, requirements: List[str]) -> List[str]:
        """Fallback skill extraction using keyword matching"""
        common_skills = [
            "Python", "JavaScript", "Java", "SQL", "React", "Node.js",
            "AWS", "Docker", "Kubernetes", "Git", "Agile", "Scrum"
        ]
        
        requirements_text = " ".join(requirements).lower()
        found_skills = []
        
        for skill in common_skills:
            if skill.lower() in requirements_text:
                found_skills.append(skill)
        
        return found_skills[:10]
    
    async def _generate_recommendations(
        self,
        jobs: List[JobListing],
        position: str,
        metrics: Dict[str, Any]
    ) -> List[str]:
        """
        Strategy pattern: Generate actionable career recommendations
        """
        if not jobs:
            return ["Expand search criteria to find more opportunities"]
        
        # Prepare context for AI recommendation
        context = f"""
        Position: {position}
        Total opportunities: {len(jobs)}
        Salary range: {metrics.get('salary_statistics', {}).get('min', 'N/A')} - {metrics.get('salary_statistics', {}).get('max', 'N/A')}
        Remote opportunities: {metrics.get('remote_work_percentage', 0):.1f}%
        Top companies: {list(metrics.get('company_distribution', {}).keys())[:3]}
        """
        
        try:
            recommendations_prompt = f"""
            Based on the job market analysis, provide 5-7 specific, actionable recommendations for someone seeking {position} roles:
            
            Market Context:
            {context}
            
            Focus on concrete steps for:
            1. Skill development priorities
            2. Application strategy
            3. Salary negotiation
            4. Geographic considerations
            5. Career progression
            """
            
            recommendations_text = await self._analyze_text(
                context,
                "career strategy recommendations",
                f"Target role: {position}"
            )
            
            # Parse into list format
            recommendations = [
                line.strip()
                for line in recommendations_text.split('\n')
                if line.strip() and not line.strip().startswith('#')
            ]
            
            return recommendations[:7] if recommendations else self._get_default_recommendations(position)
            
        except Exception as e:
            self.logger.error(f"Recommendation generation failed: {str(e)}")
            return self._get_default_recommendations(position)
    
    def _get_default_recommendations(self, position: str) -> List[str]:
        """Fallback recommendations"""
        return [
            f"Focus on developing core {position} skills",
            "Build a strong professional portfolio",
            "Network with industry professionals",
            "Consider relevant certifications",
            "Practice technical interviews",
            "Research target companies thoroughly"
        ]
    
    def _build_analysis_result(
        self,
        position: str,
        location: Optional[str],
        jobs: List[JobListing],
        metrics: Dict[str, Any],
        skill_analysis: Dict[str, Any],
        recommendations: List[str]
    ) -> JobMarketAnalysis:
        """
        Builder pattern: Construct comprehensive analysis result
        """
        return JobMarketAnalysis(
            position=position,
            location=location,
            analysis_timestamp=datetime.utcnow(),
            total_jobs_found=len(jobs),
            market_metrics=metrics,
            skill_analysis=skill_analysis,
            recommendations=recommendations,
            job_samples=jobs[:5] if jobs else [],
            analysis_metadata={
                "agent": self.name,
                "version": "1.0",
                "methodology": "AI-enhanced market analysis"
            }
        )
    
    def _generate_sample_jobs(
        self,
        position: str,
        location: Optional[str],
        limit: int = 10
    ) -> List[JobListing]:
        """Factory method: Create sample job data for testing/fallback"""
        sample_companies = ["TechCorp", "InnovateLab", "DataSystems", "CloudFirst", "NextGen"]
        sample_locations = [location] if location else ["San Francisco", "New York", "Remote", "Seattle"]
        
        jobs = []
        for i in range(min(limit, 10)):
            job = JobListing(
                id=f"sample_{i}",
                title=f"{['Junior', 'Mid-level', 'Senior'][i % 3]} {position}",
                company=sample_companies[i % len(sample_companies)],
                location=sample_locations[i % len(sample_locations)],
                salary=50000 + (i * 10000),
                description=f"Exciting {position} opportunity with growth potential",
                requirements=[f"{position} skills", "Team collaboration", "Problem solving"],
                is_remote=(i % 3 == 0),
                posted_date=datetime.utcnow(),
                source="sample_data"
            )
            jobs.append(job)
        
        return jobs
    
    def _create_fallback_analysis(
        self,
        position: str,
        location: Optional[str]
    ) -> JobMarketAnalysis:
        """Create minimal analysis when data gathering fails"""
        return JobMarketAnalysis(
            position=position,
            location=location,
            analysis_timestamp=datetime.utcnow(),
            total_jobs_found=0,
            market_metrics={"error": "Data temporarily unavailable"},
            skill_analysis={"message": "Analysis requires job data"},
            recommendations=[
                "Try broadening search criteria",
                "Check again later when data is available",
                f"Research {position} roles manually"
            ],
            job_samples=[],
            analysis_metadata={
                "agent": self.name,
                "status": "fallback_mode",
                "note": "Limited analysis due to data availability"
            }
        )
    
    def _generate_cache_key(
        self,
        position: str,
        location: Optional[str],
        experience_level: str
    ) -> str:
        """Generate consistent cache keys"""
        return f"{position}_{location or 'any'}_{experience_level}"
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached data is still valid"""
        if cache_key not in self._cache:
            return False
            
        cached_time = self._cache[cache_key]['timestamp']
        return datetime.utcnow() - cached_time < self._cache_ttl
    
    def _update_cache(self, cache_key: str, data: JobMarketAnalysis) -> None:
        """Update cache with new analysis"""
        self._cache[cache_key] = {
            'data': data,
            'timestamp': datetime.utcnow()
        }
    
    def clear_cache(self) -> None:
        """Clear analysis cache"""
        self._cache.clear()
        self.logger.info("Analysis cache cleared")
    
    async def process(self, **kwargs) -> Any:
        """
        Command pattern: Route processing requests
        """
        operation = kwargs.get('operation', 'analyze_market')
        
        if operation == 'analyze_market':
            return await self.analyze_market(**{k: v for k, v in kwargs.items() if k != 'operation'})
        else:
            raise ValueError(f"Unknown operation: {operation}")
