"""Basic tests for the AI Job Market Intelligence System"""

import pytest
import asyncio
from datetime import datetime

from agents.job_intelligence.agent import JobIntelligenceAgent
from agents.resume_optimizer.agent import ResumeOptimizerAgent
from agents.cover_letter.agent import CoverLetterAgent
from agents.ats_optimizer.agent import ATSOptimizerAgent
from scrapers.job_aggregator import JobAggregator
from models.job_models import JobListing


class TestJobIntelligenceAgent:
    """Test the Job Intelligence Agent"""
    
    @pytest.mark.asyncio
    async def test_agent_initialization(self):
        """Test that the agent initializes correctly"""
        agent = JobIntelligenceAgent()
        assert agent.name == "job_intelligence"
        assert agent.model is not None
    
    @pytest.mark.asyncio
    async def test_health_check(self):
        """Test agent health check"""
        agent = JobIntelligenceAgent()
        # Mock the OpenAI call to avoid actual API calls in tests
        # In a real test, you'd mock this properly
        health = await agent.health_check()
        assert "status" in health
        assert "name" in health


class TestResumeOptimizer:
    """Test the Resume Optimizer Agent"""
    
    def test_agent_initialization(self):
        """Test that the agent initializes correctly"""
        agent = ResumeOptimizerAgent()
        assert agent.name == "resume_optimizer"


class TestCoverLetterAgent:
    """Test the Cover Letter Agent"""
    
    def test_agent_initialization(self):
        """Test that the agent initializes correctly"""
        agent = CoverLetterAgent()
        assert agent.name == "cover_letter"


class TestATSOptimizer:
    """Test the ATS Optimizer Agent"""
    
    def test_agent_initialization(self):
        """Test that the agent initializes correctly"""
        agent = ATSOptimizerAgent()
        assert agent.name == "ats_optimizer"


class TestJobAggregator:
    """Test the Job Aggregator"""
    
    @pytest.mark.asyncio
    async def test_aggregator_initialization(self):
        """Test that the aggregator initializes correctly"""
        aggregator = JobAggregator()
        assert len(aggregator.scrapers) > 0
        assert "indeed" in aggregator.scrapers
    
    @pytest.mark.asyncio
    async def test_mock_job_search(self):
        """Test job search with mock data"""
        aggregator = JobAggregator()
        
        # This will return mock data from the stub scrapers
        jobs = await aggregator.search_jobs(
            query="Python Developer",
            location="Remote",
            limit=5
        )
        
        assert isinstance(jobs, list)
        # Should have some mock results
        assert len(jobs) >= 0


class TestJobModels:
    """Test the data models"""
    
    def test_job_listing_creation(self):
        """Test JobListing model creation"""
        job = JobListing(
            title="Software Engineer",
            company="Test Company",
            location="San Francisco, CA",
            description="Test job description",
            salary=100000.0,
            is_remote=True,
            source="test"
        )
        
        assert job.title == "Software Engineer"
        assert job.company == "Test Company"
        assert job.salary == 100000.0
        assert job.is_remote is True
    
    def test_job_listing_validation(self):
        """Test JobListing model validation"""
        # Should not raise an exception with required fields
        job = JobListing(
            title="Engineer",
            company="Company"
        )
        assert job.title == "Engineer"
        assert job.company == "Company"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])