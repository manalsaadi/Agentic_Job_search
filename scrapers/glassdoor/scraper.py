"""Glassdoor job scraper implementation (stub)"""

from typing import List, Optional, Dict, Any

from scrapers.base_scraper import BaseScraper
from models.job_models import JobListing


class GlassdoorScraper(BaseScraper):
    """Scraper for Glassdoor job listings (requires API access)"""
    
    def __init__(self):
        super().__init__("glassdoor")
        self.base_url = "https://www.glassdoor.com"
        # Note: Glassdoor requires API access for job data
        # This is a stub implementation
    
    async def search_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        company: Optional[str] = None,
        limit: int = 50,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[JobListing]:
        """Search for jobs on Glassdoor (stub implementation)"""
        
        self.logger.warning("Glassdoor scraper is a stub - requires Glassdoor API access for production use")
        
        # Return mock data for demonstration
        mock_jobs = [
            JobListing(
                id="glassdoor_mock_1",
                title=f"{query} Engineer",
                company="Innovation Inc",
                location=location or "San Francisco, CA",
                description=f"Join our team as a {query} expert...",
                requirements=["JavaScript", "Node.js", "MongoDB"],
                salary=110000.0,
                is_remote=False,
                source="glassdoor"
            )
        ]
        
        return mock_jobs[:limit]
    
    def _parse_job_listing(self, raw_data: Any) -> Optional[JobListing]:
        """Parse raw job data into JobListing model"""
        # Stub implementation
        pass