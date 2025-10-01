"""Indeed job scraper implementation"""

from typing import List, Optional, Dict, Any
import re
from datetime import datetime, timedelta
from urllib.parse import urlencode
from bs4 import BeautifulSoup

from scrapers.base_scraper import BaseScraper
from models.job_models import JobListing


class IndeedScraper(BaseScraper):
    """Scraper for Indeed job listings"""
    
    def __init__(self):
        super().__init__("indeed")
        self.base_url = "https://www.indeed.com"
        self.search_url = f"{self.base_url}/jobs"
        
        # Indeed-specific headers
        self.headers.update({
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Referer': 'https://www.indeed.com/',
        })
    
    async def search_jobs(
        self,
        query: str,
        location: Optional[str] = None,
        company: Optional[str] = None,
        limit: int = 50,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[JobListing]:
        """Search for jobs on Indeed"""
        
        self.logger.info(f"Searching Indeed for '{query}' in {location or 'any location'}")
        
        jobs = []
        start = 0
        per_page = 15  # Indeed typically shows 15 jobs per page
        
        while len(jobs) < limit:
            # Build search parameters
            params = {
                'q': query,
                'start': start,
                'limit': per_page
            }
            
            if location:
                params['l'] = location
            
            if company:
                params['q'] = f"{query} {company}"
            
            # Add filters if provided
            if filters:
                params.update(self._build_filter_params(filters))
            
            # Make search request
            search_url = f"{self.search_url}?{urlencode(params)}"
            html_content = await self._make_request(search_url)
            
            if not html_content:
                self.logger.warning(f"Failed to fetch Indeed search results for page {start // per_page + 1}")
                break
            
            # Parse job listings from HTML
            page_jobs = self._parse_search_results(html_content)
            
            if not page_jobs:
                self.logger.info("No more jobs found on Indeed")
                break
            
            jobs.extend(page_jobs)
            start += per_page
            
            # Respect the limit
            if len(jobs) >= limit:
                jobs = jobs[:limit]
                break
            
            self.logger.debug(f"Found {len(page_jobs)} jobs on page {start // per_page}")
        
        self.logger.info(f"Found {len(jobs)} total jobs on Indeed")
        return jobs
    
    def _build_filter_params(self, filters: Dict[str, Any]) -> Dict[str, str]:
        """Build Indeed-specific filter parameters"""
        params = {}
        
        # Salary filter
        if filters.get('salary_min'):
            params['salary'] = f"${int(filters['salary_min']/1000)}K+"
        
        # Remote work filter
        if filters.get('is_remote'):
            params['remotejob'] = '032b3046-06a3-4876-8dfd-474eb5e7ed11'  # Indeed's remote job filter ID
        
        # Experience level
        if filters.get('experience_level'):
            exp_map = {
                'entry': 'entry_level',
                'mid': 'mid_level',
                'senior': 'senior_level'
            }
            if filters['experience_level'][0] in exp_map:
                params['explvl'] = exp_map[filters['experience_level'][0]]
        
        # Job type
        if filters.get('employment_type'):
            type_map = {
                'full-time': 'fulltime',
                'part-time': 'parttime',
                'contract': 'contract',
                'temporary': 'temporary'
            }
            job_types = [type_map.get(t, t) for t in filters['employment_type']]
            params['jt'] = ','.join(job_types)
        
        # Date posted
        if filters.get('posted_within_days'):
            days = filters['posted_within_days']
            if days <= 1:
                params['fromage'] = '1'
            elif days <= 3:
                params['fromage'] = '3'
            elif days <= 7:
                params['fromage'] = '7'
            elif days <= 14:
                params['fromage'] = '14'
        
        return params
    
    def _parse_search_results(self, html_content: str) -> List[JobListing]:
        """Parse job listings from Indeed search results HTML"""
        
        soup = BeautifulSoup(html_content, 'html.parser')
        jobs = []
        
        # Indeed job cards have various selectors, try multiple patterns
        job_selectors = [
            'div[data-jk]',  # Modern Indeed layout
            '.jobsearch-SerpJobCard',  # Legacy layout
            '.job_seen_beacon'  # Alternative layout
        ]
        
        job_cards = []
        for selector in job_selectors:
            job_cards = soup.select(selector)
            if job_cards:
                break
        
        if not job_cards:
            self.logger.warning("No job cards found in Indeed HTML")
            return []
        
        for card in job_cards:
            try:
                job = self._parse_job_card(card)
                if job:
                    jobs.append(job)
            except Exception as e:
                self.logger.debug(f"Error parsing Indeed job card: {str(e)}")
                continue
        
        return jobs
    
    def _parse_job_card(self, card) -> Optional[JobListing]:
        """Parse a single job card from Indeed"""
        
        try:
            # Extract job ID
            job_id = card.get('data-jk') or card.get('id', '').replace('job_', '')
            
            # Extract title
            title_elem = card.select_one('h2 a[data-jk]') or card.select_one('.jobTitle a')
            title = self._clean_text(title_elem.get_text()) if title_elem else None
            
            # Extract company
            company_elem = card.select_one('[data-testid="company-name"]') or card.select_one('.companyName')
            company = self._clean_text(company_elem.get_text()) if company_elem else None
            
            # Extract location
            location_elem = card.select_one('[data-testid="job-location"]') or card.select_one('.companyLocation')
            location = self._clean_text(location_elem.get_text()) if location_elem else None
            
            # Extract salary
            salary_elem = card.select_one('[data-testid="attribute_snippet_testid"]') or card.select_one('.salary-snippet')
            salary_text = self._clean_text(salary_elem.get_text()) if salary_elem else None
            salary = self._parse_salary(salary_text)
            
            # Extract job snippet/description
            snippet_elem = card.select_one('[data-testid="job-snippet"]') or card.select_one('.summary')
            description = self._clean_text(snippet_elem.get_text()) if snippet_elem else None
            
            # Build job URL
            job_url = None
            if title_elem and job_id:
                href = title_elem.get('href')
                if href:
                    job_url = f"{self.base_url}{href}" if href.startswith('/') else href
            
            # Extract posted date (if available)
            posted_elem = card.select_one('[data-testid="myJobsStateDate"]') or card.select_one('.date')
            posted_date = self._parse_posted_date(posted_elem.get_text() if posted_elem else None)
            
            # Check if remote
            is_remote = bool(re.search(r'remote|work from home', (description or '').lower()))
            
            # Extract requirements/keywords from description
            requirements = self._extract_keywords(description) if description else []
            
            if not (title and company):
                return None
            
            return JobListing(
                id=job_id,
                title=title,
                company=company,
                location=location,
                description=description,
                requirements=requirements,
                salary=salary,
                is_remote=is_remote,
                posted_date=posted_date,
                job_url=job_url,
                source="indeed"
            )
        
        except Exception as e:
            self.logger.debug(f"Error parsing Indeed job card: {str(e)}")
            return None
    
    def _parse_job_listing(self, raw_data: Any) -> Optional[JobListing]:
        """Parse raw job data into JobListing model (for API responses)"""
        # This would be used if Indeed provided API access
        pass
    
    def _parse_posted_date(self, date_text: Optional[str]) -> Optional[datetime]:
        """Parse posted date from Indeed format"""
        if not date_text:
            return None
        
        date_text = date_text.lower().strip()
        now = datetime.now()
        
        try:
            if 'today' in date_text or 'just posted' in date_text:
                return now
            elif 'yesterday' in date_text:
                return now - timedelta(days=1)
            elif 'days ago' in date_text:
                days_match = re.search(r'(\d+)\s*days?\s*ago', date_text)
                if days_match:
                    days = int(days_match.group(1))
                    return now - timedelta(days=days)
            elif 'hours ago' in date_text:
                hours_match = re.search(r'(\d+)\s*hours?\s*ago', date_text)
                if hours_match:
                    hours = int(hours_match.group(1))
                    return now - timedelta(hours=hours)
        
        except Exception:
            pass
        
        return None
    
    async def get_job_details(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information about a specific job"""
        
        job_url = f"{self.base_url}/viewjob?jk={job_id}"
        html_content = await self._make_request(job_url)
        
        if not html_content:
            return None
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        try:
            # Extract detailed job information
            job_details = {}
            
            # Job description
            desc_elem = soup.select_one('#jobDescriptionText') or soup.select_one('.jobsearch-jobDescriptionText')
            if desc_elem:
                job_details['full_description'] = self._clean_text(desc_elem.get_text())
            
            # Company information
            company_elem = soup.select_one('[data-testid="inlineHeader-companyName"]')
            if company_elem:
                job_details['company_info'] = self._clean_text(company_elem.get_text())
            
            # Additional job metadata
            metadata_elems = soup.select('.jobsearch-JobMetadataHeader-item')
            for elem in metadata_elems:
                text = self._clean_text(elem.get_text())
                if text and '$' in text:
                    job_details['salary_info'] = text
                elif text and any(keyword in text.lower() for keyword in ['full-time', 'part-time', 'contract']):
                    job_details['employment_type'] = text
            
            return job_details
        
        except Exception as e:
            self.logger.error(f"Error parsing Indeed job details for {job_id}: {str(e)}")
            return None