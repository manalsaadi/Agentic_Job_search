"""Scrapers package initialization"""

from .base_scraper import BaseScraper
from .job_aggregator import JobAggregator
from .indeed import IndeedScraper
from .linkedin import LinkedInScraper
from .glassdoor import GlassdoorScraper
from .wellfound import WellfoundScraper

__all__ = [
    "BaseScraper",
    "JobAggregator", 
    "IndeedScraper",
    "LinkedInScraper",
    "GlassdoorScraper",
    "WellfoundScraper"
]