"""Base scraper class for all job board scrapers"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
import asyncio
import aiohttp
from datetime import datetime

from models.job_models import JobListing
from config.settings import settings
from utils.logger import get_logger


class BaseScraper(ABC):
    """Abstract base class for job board scrapers"""
    
    def __init__(self, name: str):
        self.name = name
        self.logger = get_logger(f"scraper.{name}")
        self.session: Optional[aiohttp.ClientSession] = None
        self.rate_limit_delay = settings.SCRAPING_DELAY
        self.max_concurrent = settings.MAX_CONCURRENT_REQUESTS
        self.user_agent = settings.USER_AGENT
        
        # Request configuration
        self.timeout = aiohttp.ClientTimeout(total=settings.REQUEST_TIMEOUT)
        self.headers = {
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        }
    
    async def __aenter__(self):
        """Async context manager entry"""
        if not self.session:
            self.session = aiohttp.ClientSession(
                timeout=self.timeout,
                headers=self.headers
            )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
            self.session = None
    
    async def _make_request(
        self,
        url: str,
        method: str = 'GET',
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        headers: Optional[Dict] = None
    ) -> Optional[str]:
        """Make an HTTP request with rate limiting and error handling"""
        
        if not self.session:
            raise RuntimeError("Scraper not initialized. Use async context manager.")
        
        # Merge headers
        request_headers = self.headers.copy()
        if headers:
            request_headers.update(headers)
        
        try:
            # Rate limiting
            await asyncio.sleep(self.rate_limit_delay)
            
            async with self.session.request(
                method=method,
                url=url,
                params=params,
                data=data,
                headers=request_headers
            ) as response:
                
                if response.status == 200:
                    content = await response.text()
                    self.logger.debug(f"Successfully fetched {url}")
                    return content
                
                elif response.status == 429:  # Too Many Requests
                    self.logger.warning(f"Rate limited for {url}. Waiting...")
                    await asyncio.sleep(self.rate_limit_delay * 3)
                    return None
                
                elif response.status in [403, 404]:
                    self.logger.warning(f"Access denied or not found: {url} (Status: {response.status})")
                    return None
                
                else:
                    self.logger.error(f"HTTP {response.status} error for {url}")
                    return None
        
        except asyncio.TimeoutError:
            self.logger.error(f"Timeout error for {url}")
            return None
        
        except Exception as e:
            self.logger.error(f"Request error for {url}: {str(e)}")
            return None
    
    @abstractmethod
    async def search_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        company: Optional[str] = None,
        limit: int = 50,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[JobListing]:
        """Search for jobs on the platform"""
        pass
    
    @abstractmethod
    def _parse_job_listing(self, raw_data: Any) -> Optional[JobListing]:
        """Parse raw job data into JobListing model"""
        pass
    
    def _clean_text(self, text: Optional[str]) -> Optional[str]:
        """Clean and normalize text content"""
        if not text:
            return None
        
        # Remove extra whitespace and normalize
        cleaned = ' '.join(text.strip().split())
        return cleaned if cleaned else None
    
    def _parse_salary(self, salary_text: Optional[str]) -> Optional[float]:
        """Extract salary from text"""
        if not salary_text:
            return None
        
        # Simple regex patterns for common salary formats
        import re
        
        # Remove common currency symbols and normalize
        normalized = re.sub(r'[,$]', '', salary_text.replace(',', ''))
        
        # Look for salary ranges or single values
        numbers = re.findall(r'\d+(?:\.\d+)?', normalized)
        
        if numbers:
            try:
                # If multiple numbers, take the average for ranges
                salary_values = [float(num) for num in numbers]
                
                # Handle K (thousands) notation
                if 'k' in salary_text.lower() or 'thousand' in salary_text.lower():
                    salary_values = [val * 1000 for val in salary_values]
                
                # Return average for ranges, single value otherwise
                return sum(salary_values) / len(salary_values)
            
            except ValueError:
                return None
        
        return None
    
    def _extract_keywords(self, text: Optional[str]) -> List[str]:
        """Extract potential keywords from text"""
        if not text:
            return []
        
        # Simple keyword extraction (can be enhanced with NLP)
        import re
        
        # Common job-related keywords patterns
        tech_keywords = re.findall(
            r'\b(?:Python|Java|JavaScript|React|Node\.js|SQL|AWS|Docker|Kubernetes|Git|Linux|Windows|MacOS|'
            r'HTML|CSS|MongoDB|PostgreSQL|Redis|Elasticsearch|TensorFlow|PyTorch|Pandas|NumPy|Scikit-learn|'
            r'Django|Flask|FastAPI|Express|Spring|Angular|Vue\.js|TypeScript|C\+\+|C#|Ruby|Go|Rust|Scala|'
            r'Machine Learning|Deep Learning|Data Science|DevOps|Cloud|Microservices|API|REST|GraphQL|'
            r'Agile|Scrum|CI/CD|Testing|Unit Testing|Integration Testing|Security|Cybersecurity|'
            r'Project Management|Leadership|Communication|Problem Solving|Team Work|Collaboration)\b',
            text, re.IGNORECASE
        )
        
        return list(set(tech_keywords))  # Remove duplicates
    
    async def health_check(self) -> Dict[str, Any]:
        """Check if the scraper is operational"""
        try:
            async with self:
                # Make a simple request to test connectivity
                test_url = getattr(self, 'base_url', 'https://httpbin.org/get')
                response = await self._make_request(test_url)
                
                if response:
                    return {
                        "status": "healthy",
                        "name": self.name,
                        "last_check": datetime.now().isoformat()
                    }
                else:
                    return {
                        "status": "unhealthy",
                        "name": self.name,
                        "error": "Failed to make test request"
                    }
        
        except Exception as e:
            return {
                "status": "error",
                "name": self.name,
                "error": str(e)
            }
    
    def configure(self, config: Dict[str, Any]) -> None:
        """Configure scraper settings"""
        if 'rate_limit_delay' in config:
            self.rate_limit_delay = config['rate_limit_delay']
        
        if 'max_concurrent' in config:
            self.max_concurrent = config['max_concurrent']
        
        if 'user_agent' in config:
            self.user_agent = config['user_agent']
            self.headers['User-Agent'] = self.user_agent
        
        self.logger.info(f"Scraper {self.name} configured successfully")