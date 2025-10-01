"""Job Aggregator - Coordinates job scraping across multiple platforms"""

from typing import List, Dict, Optional, Any
import asyncio
from datetime import datetime

from scrapers.linkedin.scraper import LinkedInScraper
from scrapers.indeed.scraper import IndeedScraper
from scrapers.glassdoor.scraper import GlassdoorScraper
from scrapers.wellfound.scraper import WellfoundScraper
from models.job_models import JobListing
from utils.logger import get_logger


class JobAggregator:
    """Aggregates job listings from multiple job boards"""
    
    def __init__(self):
        self.logger = get_logger(__name__)
        
        # Initialize scrapers
        self.scrapers = {
            "linkedin": LinkedInScraper(),
            "indeed": IndeedScraper(),
            "glassdoor": GlassdoorScraper(),
            "wellfound": WellfoundScraper()
        }
        
        # Default scraper priorities (can be customized)
        self.scraper_priority = ["indeed", "linkedin", "glassdoor", "wellfound"]
        
    async def search_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        company: Optional[str] = None,
        limit: int = 100,
        sources: Optional[List[str]] = None,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[JobListing]:
        """Search for jobs across multiple platforms"""
        
        self.logger.info(f"Searching for jobs: '{query}' in {location or 'any location'}")
        
        # Use specified sources or default priority
        active_sources = sources or self.scraper_priority
        
        # Distribute limit across scrapers
        per_source_limit = max(1, limit // len(active_sources))
        
        # Create search tasks for each source
        search_tasks = []
        for source in active_sources:
            if source in self.scrapers:
                task = self._search_source(
                    source, query, location, company, per_source_limit, filters
                )
                search_tasks.append(task)
            else:
                self.logger.warning(f"Unknown job source: {source}")
        
        # Execute searches concurrently
        results = await asyncio.gather(*search_tasks, return_exceptions=True)
        
        # Aggregate results
        all_jobs = []
        for i, result in enumerate(results):
            source = active_sources[i] if i < len(active_sources) else "unknown"
            
            if isinstance(result, Exception):
                self.logger.error(f"Error searching {source}: {str(result)}")
                continue
            
            if isinstance(result, list):
                all_jobs.extend(result)
                self.logger.info(f"Found {len(result)} jobs from {source}")
        
        # Remove duplicates and sort by relevance
        unique_jobs = self._deduplicate_jobs(all_jobs)
        
        # Limit final results
        final_jobs = unique_jobs[:limit]
        
        self.logger.info(f"Returning {len(final_jobs)} unique jobs from {len(active_sources)} sources")
        return final_jobs
    
    async def _search_source(
        self,
        source: str,
        query: str,
        location: Optional[str],
        company: Optional[str],
        limit: int,
        filters: Optional[Dict[str, Any]]
    ) -> List[JobListing]:
        """Search a single job source"""
        
        try:
            scraper = self.scrapers[source]
            jobs = await scraper.search_jobs(
                query=query,
                location=location,
                company=company,
                limit=limit,
                filters=filters
            )
            
            # Add source information to each job
            for job in jobs:
                job.source = source
                job.scraped_at = datetime.now()
            
            return jobs
            
        except Exception as e:
            self.logger.error(f"Error searching {source}: {str(e)}")
            return []
    
    def _deduplicate_jobs(self, jobs: List[JobListing]) -> List[JobListing]:
        """Remove duplicate jobs based on title, company, and location similarity"""
        
        if not jobs:
            return []
        
        unique_jobs = []
        seen_combinations = set()
        
        for job in jobs:
            # Create a normalized key for comparison
            title_key = job.title.lower().strip() if job.title else ""
            company_key = job.company.lower().strip() if job.company else ""
            location_key = job.location.lower().strip() if job.location else ""
            
            # Simple deduplication key
            job_key = f"{title_key}|{company_key}|{location_key}"
            
            # More sophisticated deduplication could use fuzzy matching
            if job_key not in seen_combinations:
                seen_combinations.add(job_key)
                unique_jobs.append(job)
        
        # Sort by scraped_at (newest first) and then by source priority
        source_priority_map = {source: i for i, source in enumerate(self.scraper_priority)}
        
        unique_jobs.sort(key=lambda x: (
            -(x.scraped_at.timestamp() if x.scraped_at else 0),
            source_priority_map.get(x.source, 999)
        ))
        
        return unique_jobs
    
    async def get_job_details(self, job_id: str, source: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific job"""
        
        if source not in self.scrapers:
            self.logger.error(f"Unknown job source: {source}")
            return None
        
        try:
            scraper = self.scrapers[source]
            if hasattr(scraper, 'get_job_details'):
                return await scraper.get_job_details(job_id)
            else:
                self.logger.warning(f"{source} scraper doesn't support job details")
                return None
        
        except Exception as e:
            self.logger.error(f"Error getting job details from {source}: {str(e)}")
            return None
    
    async def get_company_jobs(
        self,
        company_name: str,
        limit: int = 50,
        sources: Optional[List[str]] = None
    ) -> List[JobListing]:
        """Get all jobs from a specific company across platforms"""
        
        return await self.search_jobs(
            query="",  # Empty query to get all jobs
            company=company_name,
            limit=limit,
            sources=sources
        )
    
    async def health_check(self) -> Dict[str, Any]:
        """Check the health status of all scrapers"""
        
        health_status = {}
        
        for source, scraper in self.scrapers.items():
            try:
                if hasattr(scraper, 'health_check'):
                    status = await scraper.health_check()
                else:
                    # Basic availability check
                    status = {"status": "unknown", "message": "Health check not implemented"}
                
                health_status[source] = status
            
            except Exception as e:
                health_status[source] = {
                    "status": "error",
                    "message": str(e)
                }
        
        overall_healthy = all(
            status.get("status") in ["healthy", "unknown"] 
            for status in health_status.values()
        )
        
        return {
            "overall_status": "healthy" if overall_healthy else "degraded",
            "scrapers": health_status,
            "total_scrapers": len(self.scrapers),
            "active_scrapers": len([s for s in health_status.values() if s.get("status") == "healthy"])
        }
    
    def get_supported_sources(self) -> List[str]:
        """Get list of supported job sources"""
        return list(self.scrapers.keys())
    
    def configure_scraper(self, source: str, config: Dict[str, Any]) -> bool:
        """Configure a specific scraper"""
        
        if source not in self.scrapers:
            self.logger.error(f"Unknown scraper: {source}")
            return False
        
        try:
            scraper = self.scrapers[source]
            if hasattr(scraper, 'configure'):
                scraper.configure(config)
                return True
            else:
                self.logger.warning(f"{source} scraper doesn't support configuration")
                return False
        
        except Exception as e:
            self.logger.error(f"Error configuring {source} scraper: {str(e)}")
            return False