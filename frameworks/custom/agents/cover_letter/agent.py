"""Cover Letter Generator Agent - Following enterprise architecture best practices"""

from typing import Dict, List, Optional, Any, Union
from pathlib import Path
import re
from datetime import datetime

from agents.base_agent import BaseAgent
from models.cover_letter_models import CoverLetter, PersonalizationInsight
from utils.logger import get_logger


class CoverLetterAgent(BaseAgent):
    """
    Cover Letter Generation Agent following Clean Architecture principles
    
    Responsibility: Personalized cover letter creation and company research
    Domain: Professional correspondence and job application optimization
    """
    
    def __init__(self):
        super().__init__("cover_letter")
        # Strategy pattern for different letter styles
        self._letter_styles = {
            "professional": self._professional_style_strategy,
            "creative": self._creative_style_strategy,
            "technical": self._technical_style_strategy,
            "executive": self._executive_style_strategy
        }
        # Template pattern for letter structures
        self._letter_templates = {
            "standard": self._standard_letter_template,
            "story_driven": self._story_driven_template,
            "achievement_focused": self._achievement_focused_template
        }
    
    async def generate_cover_letter(
        self,
        resume_text: str,
        job_description: str,
        company_info: Optional[Dict[str, Any]] = None,
        applicant_info: Optional[Dict[str, Any]] = None,
        style: str = "professional",
        template: str = "standard",
        customization_level: str = "standard"
    ) -> CoverLetter:
        """
        Facade pattern: Main entry point for cover letter generation
        
        Args:
            resume_text: Applicant's resume content
            job_description: Target job posting
            company_info: Company research data (optional)
            applicant_info: Additional applicant details (optional)
            style: Letter style ("professional", "creative", "technical", "executive")
            template: Letter structure template
            customization_level: Level of personalization ("basic", "standard", "advanced")
            
        Returns:
            CoverLetter: Comprehensive cover letter with metadata
        """
        await self.initialize()
        
        self.logger.info(f"Generating cover letter with {style} style and {customization_level} customization")
        
        try:
            # Template Method pattern: Define generation workflow
            return await self._execute_generation_workflow(
                resume_text, job_description, company_info, 
                applicant_info, style, template, customization_level
            )
            
        except Exception as e:
            self.logger.error(f"Cover letter generation failed: {str(e)}")
            raise
    
    async def _execute_generation_workflow(
        self,
        resume_text: str,
        job_description: str,
        company_info: Optional[Dict[str, Any]],
        applicant_info: Optional[Dict[str, Any]],
        style: str,
        template: str,
        customization_level: str
    ) -> CoverLetter:
        """
        Template Method pattern: Define the generation algorithm structure
        """
        # Step 1: Extract and analyze job requirements
        job_analysis = await self._analyze_job_posting(job_description)
        
        # Step 2: Extract applicant profile from resume
        applicant_profile = await self._extract_applicant_profile(resume_text, applicant_info)
        
        # Step 3: Conduct company research and insights
        company_insights = await self._research_company_context(
            job_description, company_info, customization_level
        )
        
        # Step 4: Identify personalization opportunities
        personalization_insights = await self._identify_personalization_opportunities(
            applicant_profile, job_analysis, company_insights
        )
        
        # Step 5: Generate letter content using selected style and template
        letter_content = await self._generate_letter_content(
            applicant_profile, job_analysis, company_insights,
            personalization_insights, style, template
        )
        
        # Step 6: Optimize and refine the letter
        optimized_content = await self._optimize_letter_content(
            letter_content, job_analysis, style, customization_level
        )
        
        # Step 7: Build comprehensive result (Builder pattern)
        return self._build_cover_letter_result(
            optimized_content, applicant_profile, job_analysis,
            company_insights, personalization_insights, style, template
        )
    
    async def _analyze_job_posting(self, job_description: str) -> Dict[str, Any]:
        """
        Strategy pattern: Comprehensive job posting analysis
        """
        # Extract basic information
        job_title = self._extract_job_title(job_description)
        company_name = self._extract_company_name(job_description)
        
        # AI-powered analysis
        job_analysis = await self._ai_job_analysis(job_description)
        
        # Extract requirements and qualifications
        requirements = self._extract_job_requirements(job_description)
        
        # Identify company culture indicators
        culture_indicators = self._extract_culture_indicators(job_description)
        
        # Analyze job posting tone and style
        posting_analysis = await self._analyze_posting_tone(job_description)
        
        return {
            "job_title": job_title,
            "company_name": company_name,
            "ai_analysis": job_analysis,
            "requirements": requirements,
            "culture_indicators": culture_indicators,
            "posting_tone": posting_analysis,
            "keywords": self.extract_keywords(job_description, max_keywords=15),
            "analysis_timestamp": datetime.utcnow()
        }
    
    def _extract_job_title(self, job_description: str) -> str:
        """Extract job title using multiple strategies"""
        # Strategy 1: Look for common title patterns in first few lines
        lines = job_description.split('\n')[:5]
        
        for line in lines:
            line = line.strip()
            if (len(line) < 80 and 
                any(word in line.lower() for word in [
                    'engineer', 'manager', 'analyst', 'developer', 'specialist',
                    'coordinator', 'director', 'lead', 'senior', 'junior'
                ]) and
                not any(word in line.lower() for word in ['job', 'position', 'description', 'summary'])):
                return line
        
        # Strategy 2: Look for title patterns
        title_patterns = [
            r'(?i)(?:job\s+title|position)[:\s]+([^\n\r]+)',
            r'(?i)(?:role|title)[:\s]+([^\n\r]+)',
            r'(?i)^([A-Z][^.!?\n\r]{10,60})(?:\s*[-–—]\s*[A-Z])?'
        ]
        
        for pattern in title_patterns:
            match = re.search(pattern, job_description)
            if match:
                title = match.group(1).strip()
                if len(title) < 80:
                    return title
        
        return "Position"
    
    def _extract_company_name(self, job_description: str) -> str:
        """Extract company name using pattern recognition"""
        # Look for company name patterns
        company_patterns = [
            r'(?i)(?:company|organization|employer)[:\s]+([A-Z][^\n\r,]{2,40})',
            r'(?i)(?:at|@)\s+([A-Z][A-Za-z\s&.,]{2,30})\s+(?:we|is|are)',
            r'(?i)(?:join|work\s+at)\s+([A-Z][A-Za-z\s&.,]{2,30})',
        ]
        
        for pattern in company_patterns:
            match = re.search(pattern, job_description)
            if match:
                company = match.group(1).strip()
                # Clean up common suffixes
                company = re.sub(r'\s+(?:Inc|LLC|Corp|Ltd|Co)\.?$', '', company)
                if len(company) > 2 and len(company) < 50:
                    return company
        
        return "the company"
    
    async def _ai_job_analysis(self, job_description: str) -> Dict[str, Any]:
        """Use AI to extract structured job insights"""
        analysis_prompt = f"""
        Analyze this job posting for cover letter personalization:
        
        {job_description}
        
        Extract and provide:
        1. Key responsibilities and duties
        2. Required skills and qualifications
        3. Company culture and values mentioned
        4. Growth and learning opportunities
        5. Team structure and collaboration aspects
        6. Technical requirements and tools
        7. Career level (entry/mid/senior/executive)
        8. Industry context and market position
        
        Provide structured insights for personalized cover letter creation.
        """
        
        try:
            analysis_result = await self._analyze_text(
                job_description,
                "job posting analysis for cover letter",
                "Focus on personalization opportunities and company culture"
            )
            
            return {
                "detailed_analysis": analysis_result,
                "analysis_method": "AI-powered NLP",
                "confidence": "high"
            }
            
        except Exception as e:
            self.logger.error(f"AI job analysis failed: {str(e)}")
            return {
                "detailed_analysis": "AI analysis temporarily unavailable",
                "analysis_method": "fallback",
                "confidence": "low"
            }
    
    def _extract_job_requirements(self, job_description: str) -> Dict[str, List[str]]:
        """Extract and categorize job requirements"""
        # Technical skills patterns
        tech_skills = re.findall(
            r'\b(?:Python|Java|JavaScript|React|Node\.js|SQL|AWS|Docker|Kubernetes|Git|Linux)\b',
            job_description, re.I
        )
        
        # Experience patterns
        experience_matches = re.findall(
            r'(\d+)[\+\-\s]*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)',
            job_description, re.I
        )
        
        # Education patterns
        education_matches = re.findall(
            r'\b(?:Bachelor|Master|PhD|degree|diploma|certification)\b[^.]*',
            job_description, re.I
        )
        
        # Soft skills patterns
        soft_skills = re.findall(
            r'\b(?:leadership|communication|teamwork|problem[\s\-]?solving|analytical|creative|adaptable)\b',
            job_description, re.I
        )
        
        return {
            "technical_skills": list(set(tech_skills)),
            "experience_requirements": experience_matches,
            "education_requirements": education_matches[:3],
            "soft_skills": list(set(soft_skills)),
            "years_experience": experience_matches[0] if experience_matches else "Not specified"
        }
    
    def _extract_culture_indicators(self, job_description: str) -> Dict[str, Any]:
        """Extract company culture and value indicators"""
        culture_keywords = {
            "innovation": ["innovative", "cutting-edge", "pioneering", "breakthrough"],
            "collaboration": ["team", "collaborate", "partnership", "together"],
            "growth": ["growth", "learning", "development", "career", "advancement"],
            "diversity": ["diverse", "inclusive", "equity", "belonging"],
            "flexibility": ["flexible", "remote", "work-life", "balance"],
            "excellence": ["excellence", "quality", "best-in-class", "world-class"]
        }
        
        culture_indicators = {}
        job_lower = job_description.lower()
        
        for category, keywords in culture_keywords.items():
            matches = [kw for kw in keywords if kw in job_lower]
            if matches:
                culture_indicators[category] = matches
        
        # Extract company values mentions
        values_patterns = [
            r'(?i)(?:our\s+)?(?:values|principles|mission|vision)[:\s]+([^.!?\n\r]{10,100})',
            r'(?i)we\s+(?:believe|value|stand\s+for)[:\s]+([^.!?\n\r]{10,100})'
        ]
        
        values_mentions = []
        for pattern in values_patterns:
            matches = re.findall(pattern, job_description)
            values_mentions.extend(matches)
        
        return {
            "culture_categories": culture_indicators,
            "values_mentions": values_mentions[:3],  # Limit to 3 mentions
            "culture_strength": len(culture_indicators)
        }
    
    async def _analyze_posting_tone(self, job_description: str) -> Dict[str, Any]:
        """Analyze the tone and style of job posting"""
        tone_analysis_prompt = f"""
        Analyze the tone and communication style of this job posting:
        
        {job_description[:800]}...
        
        Determine:
        1. Communication style (formal, casual, professional, friendly)
        2. Company personality (corporate, startup, innovative, traditional)
        3. Urgency level (urgent, standard, relaxed)
        4. Inclusivity language usage
        5. Technical vs. business language balance
        
        This will help match the cover letter tone appropriately.
        """
        
        try:
            tone_analysis = await self._analyze_text(
                job_description,
                "tone and style analysis",
                "Focus on communication style and company personality"
            )
            
            return {
                "tone_analysis": tone_analysis,
                "communication_style": self._determine_communication_style(job_description),
                "formality_level": self._assess_formality_level(job_description)
            }
            
        except Exception as e:
            self.logger.error(f"Tone analysis failed: {str(e)}")
            return {
                "tone_analysis": "Analysis unavailable",
                "communication_style": "professional",
                "formality_level": "moderate"
            }
    
    def _determine_communication_style(self, text: str) -> str:
        """Determine communication style from text patterns"""
        casual_indicators = ["we're", "you'll", "awesome", "cool", "amazing", "love"]
        formal_indicators = ["shall", "pursuant", "hereby", "aforementioned"]
        
        casual_count = sum(1 for word in casual_indicators if word in text.lower())
        formal_count = sum(1 for word in formal_indicators if word in text.lower())
        
        if casual_count > formal_count + 2:
            return "casual"
        elif formal_count > casual_count + 2:
            return "formal"
        else:
            return "professional"
    
    def _assess_formality_level(self, text: str) -> str:
        """Assess formality level of the text"""
        word_count = len(text.split())
        long_sentences = len([s for s in text.split('.') if len(s.split()) > 20])
        
        if long_sentences / max(1, word_count // 100) > 0.3:
            return "high"
        elif "!" in text or "we're looking for" in text.lower():
            return "low"
        else:
            return "moderate"
    
    async def _extract_applicant_profile(
        self,
        resume_text: str,
        applicant_info: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Adapter pattern: Extract comprehensive applicant profile
        """
        # Extract basic information from resume
        profile = {
            "name": self._extract_name_from_resume(resume_text),
            "contact_info": self._extract_contact_info(resume_text),
            "summary": self._extract_professional_summary(resume_text),
            "experience": await self._extract_experience_highlights(resume_text),
            "skills": self._extract_skills_from_resume(resume_text),
            "education": self._extract_education_info(resume_text),
            "achievements": await self._extract_key_achievements(resume_text)
        }
        
        # Merge with additional applicant info if provided
        if applicant_info:
            profile.update(applicant_info)
        
        return profile
    
    def _extract_name_from_resume(self, resume_text: str) -> str:
        """Extract applicant name from resume"""
        lines = resume_text.split('\n')[:5]  # Check first 5 lines
        
        for line in lines:
            line = line.strip()
            # Look for name patterns (2-4 words, proper case)
            if (re.match(r'^[A-Z][a-z]+(?: [A-Z][a-z]+){1,3}$', line) and
                len(line) < 50 and
                not any(word in line.lower() for word in ['email', 'phone', 'address', 'street'])):
                return line
        
        return "Applicant"
    
    def _extract_contact_info(self, resume_text: str) -> Dict[str, str]:
        """Extract contact information from resume"""
        contact_info = {}
        
        # Extract email
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', resume_text)
        if email_match:
            contact_info["email"] = email_match.group()
        
        # Extract phone
        phone_match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', resume_text)
        if phone_match:
            contact_info["phone"] = phone_match.group()
        
        # Extract location (city, state pattern)
        location_match = re.search(r'\b[A-Z][a-z]+,\s*[A-Z]{2}\b', resume_text)
        if location_match:
            contact_info["location"] = location_match.group()
        
        return contact_info
    
    def _extract_professional_summary(self, resume_text: str) -> str:
        """Extract professional summary or objective"""
        # Look for summary sections
        summary_patterns = [
            r'(?i)(?:professional\s+)?(?:summary|profile|objective|overview)[:\s\n]+(.*?)(?:\n\s*\n|\n(?:[A-Z\s]{2,}:))',
            r'(?i)(?:career\s+)?(?:objective|goal)[:\s\n]+(.*?)(?:\n\s*\n|\n(?:[A-Z\s]{2,}:))'
        ]
        
        for pattern in summary_patterns:
            match = re.search(pattern, resume_text, re.DOTALL)
            if match:
                summary = match.group(1).strip()
                if len(summary) > 50 and len(summary) < 500:
                    return summary
        
        # Fallback: Take first paragraph that's not contact info
        paragraphs = resume_text.split('\n\n')
        for paragraph in paragraphs[:3]:
            paragraph = paragraph.strip()
            if (len(paragraph) > 100 and 
                not re.search(r'@|phone|\(\d{3}\)', paragraph, re.I)):
                return paragraph[:300]
        
        return "Experienced professional seeking new opportunities"
    
    async def _extract_experience_highlights(self, resume_text: str) -> List[Dict[str, str]]:
        """Extract key experience highlights using AI"""
        experience_prompt = f"""
        Extract the most impressive and relevant work experiences from this resume:
        
        {resume_text}
        
        For each experience, identify:
        1. Job title and company
        2. Key achievements and quantifiable results
        3. Relevant skills demonstrated
        4. Leadership or impact examples
        
        Focus on experiences that would be most impressive to potential employers.
        Limit to top 3-4 experiences.
        """
        
        try:
            experience_analysis = await self._analyze_text(
                resume_text,
                "experience extraction",
                "Focus on achievements, leadership, and quantifiable results"
            )
            
            # Parse the analysis into structured format
            experiences = []
            experience_sections = experience_analysis.split('\n\n')
            
            for section in experience_sections[:4]:  # Limit to 4 experiences
                if len(section.strip()) > 50:
                    experiences.append({
                        "highlight": section.strip(),
                        "relevance": "high"
                    })
            
            return experiences
            
        except Exception as e:
            self.logger.error(f"Experience extraction failed: {str(e)}")
            return [{
                "highlight": "Experienced professional with proven track record",
                "relevance": "medium"
            }]
    
    def _extract_skills_from_resume(self, resume_text: str) -> Dict[str, List[str]]:
        """Extract and categorize skills from resume"""
        # Technical skills patterns
        tech_skills = re.findall(
            r'\b(?:Python|Java|JavaScript|React|Node\.js|SQL|AWS|Docker|Git|Linux|Excel|Tableau)\b',
            resume_text, re.I
        )
        
        # Soft skills patterns
        soft_skills = re.findall(
            r'\b(?:leadership|management|communication|teamwork|problem[\s\-]?solving|analytical|strategic)\b',
            resume_text, re.I
        )
        
        # Certifications
        certifications = re.findall(
            r'\b(?:certified|certification|AWS|PMP|CISSP|CPA|MBA)\b[^.]*',
            resume_text, re.I
        )
        
        return {
            "technical": list(set([skill.title() for skill in tech_skills])),
            "soft_skills": list(set([skill.title() for skill in soft_skills])),
            "certifications": list(set(certifications[:3]))  # Limit to 3
        }
    
    def _extract_education_info(self, resume_text: str) -> Dict[str, str]:
        """Extract education information"""
        education_info = {}
        
        # Degree patterns
        degree_match = re.search(
            r'\b(?:Bachelor|Master|PhD|B\.?[AS]\.?|M\.?[AS]\.?|Ph\.?D\.?)\b[^.\n]*',
            resume_text, re.I
        )
        if degree_match:
            education_info["degree"] = degree_match.group()
        
        # University patterns
        university_match = re.search(
            r'\b(?:University|College|Institute)\s+(?:of\s+)?[A-Z][^.\n,]{5,40}',
            resume_text, re.I
        )
        if university_match:
            education_info["institution"] = university_match.group()
        
        return education_info
    
    async def _extract_key_achievements(self, resume_text: str) -> List[str]:
        """Extract quantifiable achievements using AI"""
        achievements_prompt = f"""
        Extract the most impressive quantifiable achievements from this resume:
        
        {resume_text}
        
        Focus on:
        1. Achievements with numbers, percentages, or dollar amounts
        2. Awards, recognitions, or special accomplishments  
        3. Leadership achievements or team building successes
        4. Innovation or process improvement results
        5. Revenue generation or cost savings
        
        Return the top 3-5 most impressive achievements.
        """
        
        try:
            achievements_analysis = await self._analyze_text(
                resume_text,
                "achievements extraction",
                "Focus on quantifiable results and major accomplishments"
            )
            
            # Parse achievements into list
            achievement_lines = [
                line.strip() for line in achievements_analysis.split('\n')
                if line.strip() and len(line.strip()) > 30
            ]
            
            return achievement_lines[:5]  # Limit to 5 achievements
            
        except Exception as e:
            self.logger.error(f"Achievement extraction failed: {str(e)}")
            return ["Proven track record of delivering results"]
    
    async def _research_company_context(
        self,
        job_description: str,
        company_info: Optional[Dict[str, Any]],
        customization_level: str
    ) -> Dict[str, Any]:
        """
        Strategy pattern: Research company context based on customization level
        """
        company_context = {
            "basic_info": {
                "name": self._extract_company_name(job_description),
                "industry": "Technology",  # Default fallback
                "size": "Unknown"
            }
        }
        
        # Merge provided company info
        if company_info:
            company_context["basic_info"].update(company_info)
        
        # Enhanced research based on customization level
        if customization_level in ["standard", "advanced"]:
            # Extract company information from job posting
            company_context["posting_insights"] = self._extract_company_insights_from_posting(job_description)
        
        if customization_level == "advanced":
            # AI-powered company analysis
            company_context["ai_insights"] = await self._ai_company_research(job_description, company_info)
        
        return company_context
    
    def _extract_company_insights_from_posting(self, job_description: str) -> Dict[str, Any]:
        """Extract company insights directly from job posting"""
        insights = {
            "mentioned_products": [],
            "team_structure": [],
            "company_stage": "established",  # Default
            "work_environment": "office"  # Default
        }
        
        # Look for product mentions
        product_patterns = [
            r'(?i)our\s+(?:platform|product|solution|service|app)[^\.\n]{10,50}',
            r'(?i)we\s+(?:build|develop|create|offer)[^\.\n]{10,50}'
        ]
        
        for pattern in product_patterns:
            matches = re.findall(pattern, job_description)
            insights["mentioned_products"].extend(matches[:2])
        
        # Analyze work environment
        if any(word in job_description.lower() for word in ["remote", "distributed", "work from home"]):
            insights["work_environment"] = "remote-friendly"
        elif "hybrid" in job_description.lower():
            insights["work_environment"] = "hybrid"
        
        # Analyze company stage
        if any(word in job_description.lower() for word in ["startup", "early stage", "founding"]):
            insights["company_stage"] = "startup"
        elif any(word in job_description.lower() for word in ["enterprise", "fortune", "established"]):
            insights["company_stage"] = "enterprise"
        
        return insights
    
    async def _ai_company_research(
        self,
        job_description: str,
        company_info: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """AI-powered company research and analysis"""
        research_prompt = f"""
        Based on this job posting, provide insights about the company:
        
        {job_description}
        
        Additional company info: {company_info if company_info else "None provided"}
        
        Provide insights on:
        1. Company culture and values
        2. Growth stage and market position
        3. Technology focus and innovation areas
        4. Team structure and collaboration style
        5. Career development opportunities
        6. Competitive advantages mentioned
        
        This will help create a personalized cover letter.
        """
        
        try:
            research_result = await self._analyze_text(
                job_description,
                "company research and analysis",
                f"Company context: {company_info if company_info else 'Limited info'}"
            )
            
            return {
                "ai_research": research_result,
                "research_confidence": "medium",
                "research_method": "AI analysis of job posting"
            }
            
        except Exception as e:
            self.logger.error(f"AI company research failed: {str(e)}")
            return {
                "ai_research": "Company research temporarily unavailable",
                "research_confidence": "low",
                "research_method": "fallback"
            }
    
    async def _identify_personalization_opportunities(
        self,
        applicant_profile: Dict[str, Any],
        job_analysis: Dict[str, Any],
        company_insights: Dict[str, Any]
    ) -> List[PersonalizationInsight]:
        """
        Observer pattern: Identify multiple personalization opportunities
        """
        insights = []
        
        # Skill alignment opportunities
        skill_insights = self._identify_skill_alignment(applicant_profile, job_analysis)
        insights.extend(skill_insights)
        
        # Experience relevance opportunities
        experience_insights = self._identify_experience_relevance(applicant_profile, job_analysis)
        insights.extend(experience_insights)
        
        # Company culture alignment opportunities
        culture_insights = self._identify_culture_alignment(applicant_profile, company_insights)
        insights.extend(culture_insights)
        
        # Achievement highlighting opportunities
        achievement_insights = self._identify_achievement_opportunities(applicant_profile, job_analysis)
        insights.extend(achievement_insights)
        
        # Prioritize and limit insights
        prioritized_insights = sorted(insights, key=lambda x: x.priority_score, reverse=True)
        return prioritized_insights[:8]  # Limit to top 8 insights
    
    def _identify_skill_alignment(
        self,
        applicant_profile: Dict[str, Any],
        job_analysis: Dict[str, Any]
    ) -> List[PersonalizationInsight]:
        """Identify skill alignment opportunities"""
        insights = []
        
        applicant_skills = []
        if "skills" in applicant_profile:
            for skill_category in applicant_profile["skills"].values():
                if isinstance(skill_category, list):
                    applicant_skills.extend([s.lower() for s in skill_category])
        
        job_keywords = [kw.lower() for kw in job_analysis.get("keywords", [])]
        
        # Find matching skills
        matching_skills = [skill for skill in applicant_skills if skill in ' '.join(job_keywords)]
        
        if matching_skills:
            insights.append(PersonalizationInsight(
                type="skill_match",
                content=f"Highlight alignment in {', '.join(matching_skills[:3])}",
                priority_score=85,
                section="body_paragraph_1"
            ))
        
        return insights
    
    def _identify_experience_relevance(
        self,
        applicant_profile: Dict[str, Any],
        job_analysis: Dict[str, Any]
    ) -> List[PersonalizationInsight]:
        """Identify experience relevance opportunities"""
        insights = []
        
        if "experience" in applicant_profile:
            experiences = applicant_profile["experience"]
            if experiences and len(experiences) > 0:
                insights.append(PersonalizationInsight(
                    type="experience_highlight",
                    content=f"Connect relevant experience: {experiences[0].get('highlight', '')[:100]}...",
                    priority_score=80,
                    section="body_paragraph_1"
                ))
        
        return insights
    
    def _identify_culture_alignment(
        self,
        applicant_profile: Dict[str, Any],
        company_insights: Dict[str, Any]
    ) -> List[PersonalizationInsight]:
        """Identify company culture alignment opportunities"""
        insights = []
        
        culture_indicators = company_insights.get("basic_info", {}).get("culture_indicators", {})
        
        if culture_indicators:
            insights.append(PersonalizationInsight(
                type="culture_alignment",
                content="Connect personal values with company culture",
                priority_score=70,
                section="body_paragraph_2"
            ))
        
        return insights
    
    def _identify_achievement_opportunities(
        self,
        applicant_profile: Dict[str, Any],
        job_analysis: Dict[str, Any]
    ) -> List[PersonalizationInsight]:
        """Identify achievement highlighting opportunities"""
        insights = []
        
        if "achievements" in applicant_profile:
            achievements = applicant_profile["achievements"]
            if achievements:
                insights.append(PersonalizationInsight(
                    type="achievement_highlight",
                    content=f"Showcase key achievement: {achievements[0][:100]}...",
                    priority_score=75,
                    section="body_paragraph_2"
                ))
        
        return insights
    
    async def _generate_letter_content(
        self,
        applicant_profile: Dict[str, Any],
        job_analysis: Dict[str, Any],
        company_insights: Dict[str, Any],
        personalization_insights: List[PersonalizationInsight],
        style: str,
        template: str
    ) -> str:
        """
        Factory + Template pattern: Generate letter content using selected style and template
        """
        # Select appropriate style strategy
        style_strategy = self._letter_styles.get(style, self._letter_styles["professional"])
        
        # Select appropriate template
        template_strategy = self._letter_templates.get(template, self._letter_templates["standard"])
        
        # Generate content using selected strategies
        letter_content = await template_strategy(
            applicant_profile, job_analysis, company_insights,
            personalization_insights, style_strategy
        )
        
        return letter_content
    
    async def _professional_style_strategy(
        self,
        content_elements: Dict[str, Any]
    ) -> Dict[str, str]:
        """Professional style content generation"""
        return {
            "tone": "professional and respectful",
            "language_complexity": "moderate",
            "formality": "high",
            "personality": "confident but humble"
        }
    
    async def _creative_style_strategy(
        self,
        content_elements: Dict[str, Any]
    ) -> Dict[str, str]:
        """Creative style content generation"""
        return {
            "tone": "engaging and enthusiastic",
            "language_complexity": "varied",
            "formality": "moderate",
            "personality": "dynamic and innovative"
        }
    
    async def _technical_style_strategy(
        self,
        content_elements: Dict[str, Any]
    ) -> Dict[str, str]:
        """Technical style content generation"""
        return {
            "tone": "precise and detail-oriented",
            "language_complexity": "technical",
            "formality": "high",
            "personality": "analytical and solution-focused"
        }
    
    async def _executive_style_strategy(
        self,
        content_elements: Dict[str, Any]
    ) -> Dict[str, str]:
        """Executive style content generation"""
        return {
            "tone": "authoritative and strategic",
            "language_complexity": "sophisticated",
            "formality": "very high",
            "personality": "leadership-focused and results-driven"
        }
    
    async def _standard_letter_template(
        self,
        applicant_profile: Dict[str, Any],
        job_analysis: Dict[str, Any],
        company_insights: Dict[str, Any],
        personalization_insights: List[PersonalizationInsight],
        style_strategy
    ) -> str:
        """Standard business letter template"""
        
        # Get style characteristics
        style_chars = await style_strategy({})
        
        # Build personalization context
        personalization_context = "\n".join([
            f"- {insight.content}" for insight in personalization_insights[:5]
        ])
        
        generation_prompt = f"""
        Create a professional cover letter with this structure:
        
        APPLICANT INFO:
        Name: {applicant_profile.get('name', 'Applicant')}
        Summary: {applicant_profile.get('summary', '')[:200]}
        Key Skills: {', '.join(applicant_profile.get('skills', {}).get('technical', [])[:5])}
        
        JOB INFO:
        Position: {job_analysis.get('job_title', 'Position')}
        Company: {job_analysis.get('company_name', 'Company')}
        Key Requirements: {', '.join(job_analysis.get('keywords', [])[:5])}
        
        PERSONALIZATION OPPORTUNITIES:
        {personalization_context}
        
        STYLE: {style_chars}
        
        Create a cover letter with:
        1. Professional header with date and contact info
        2. Compelling opening paragraph that mentions the specific position
        3. Body paragraph highlighting relevant experience and skills
        4. Body paragraph connecting with company culture and showing research
        5. Strong closing with call to action
        
        Make it engaging, specific, and tailored to this opportunity.
        """
        
        try:
            letter_content = await self._analyze_text(
                f"Job: {job_analysis.get('job_title')} at {job_analysis.get('company_name')}",
                "professional cover letter generation",
                generation_prompt
            )
            
            return letter_content
            
        except Exception as e:
            self.logger.error(f"Letter generation failed: {str(e)}")
            return self._generate_fallback_letter(applicant_profile, job_analysis)
    
    async def _story_driven_template(
        self,
        applicant_profile: Dict[str, Any],
        job_analysis: Dict[str, Any],
        company_insights: Dict[str, Any],
        personalization_insights: List[PersonalizationInsight],
        style_strategy
    ) -> str:
        """Story-driven narrative template"""
        # Similar structure but with narrative focus
        return await self._standard_letter_template(
            applicant_profile, job_analysis, company_insights, 
            personalization_insights, style_strategy
        )
    
    async def _achievement_focused_template(
        self,
        applicant_profile: Dict[str, Any],
        job_analysis: Dict[str, Any],
        company_insights: Dict[str, Any],
        personalization_insights: List[PersonalizationInsight],
        style_strategy
    ) -> str:
        """Achievement-focused template"""
        # Similar structure but with achievement emphasis
        return await self._standard_letter_template(
            applicant_profile, job_analysis, company_insights, 
            personalization_insights, style_strategy
        )
    
    def _generate_fallback_letter(
        self,
        applicant_profile: Dict[str, Any],
        job_analysis: Dict[str, Any]
    ) -> str:
        """Generate fallback letter when AI generation fails"""
        name = applicant_profile.get('name', 'Applicant')
        position = job_analysis.get('job_title', 'Position')
        company = job_analysis.get('company_name', 'Company')
        
        return f"""Dear Hiring Manager,

I am writing to express my strong interest in the {position} position at {company}. With my background and experience, I am excited about the opportunity to contribute to your team.

My professional experience has equipped me with the skills and knowledge necessary to excel in this role. I am particularly drawn to {company}'s commitment to innovation and excellence.

I would welcome the opportunity to discuss how my experience and enthusiasm can contribute to {company}'s continued success. Thank you for considering my application.

Sincerely,
{name}"""
    
    async def _optimize_letter_content(
        self,
        letter_content: str,
        job_analysis: Dict[str, Any],
        style: str,
        customization_level: str
    ) -> str:
        """Optimize and refine the generated letter"""
        if customization_level == "basic":
            return letter_content  # No optimization for basic level
        
        optimization_prompt = f"""
        Optimize this cover letter for better impact and professionalism:
        
        Current Letter:
        {letter_content}
        
        Job Context:
        Position: {job_analysis.get('job_title')}
        Company: {job_analysis.get('company_name')}
        Key Requirements: {', '.join(job_analysis.get('keywords', [])[:5])}
        
        Style: {style}
        
        Improvements to make:
        1. Enhance opening hook and engagement
        2. Strengthen connection to company and role
        3. Improve flow and transitions
        4. Add more specific examples if possible
        5. Strengthen call to action
        6. Ensure appropriate tone and professionalism
        
        Return the optimized cover letter.
        """
        
        try:
            optimized_content = await self._analyze_text(
                letter_content,
                "cover letter optimization",
                f"Job context: {job_analysis.get('job_title')} at {job_analysis.get('company_name')}"
            )
            
            return optimized_content
            
        except Exception as e:
            self.logger.error(f"Letter optimization failed: {str(e)}")
            return letter_content  # Return original if optimization fails
    
    def _build_cover_letter_result(
        self,
        letter_content: str,
        applicant_profile: Dict[str, Any],
        job_analysis: Dict[str, Any],
        company_insights: Dict[str, Any],
        personalization_insights: List[PersonalizationInsight],
        style: str,
        template: str
    ) -> CoverLetter:
        """
        Builder pattern: Construct comprehensive cover letter result
        """
        return CoverLetter(
            content=letter_content,
            applicant_profile=applicant_profile,
            job_analysis=job_analysis,
            company_insights=company_insights,
            personalization_insights=personalization_insights,
            generation_metadata={
                "style": style,
                "template": template,
                "agent": self.name,
                "timestamp": datetime.utcnow(),
                "version": "2.0",
                "methodology": "AI-enhanced personalized generation"
            }
        )
    
    async def process(self, **kwargs) -> Any:
        """
        Command pattern: Route processing requests
        """
        operation = kwargs.get('operation', 'generate_cover_letter')
        
        if operation == 'generate_cover_letter':
            return await self.generate_cover_letter(
                kwargs.get('resume_text'),
                kwargs.get('job_description'),
                kwargs.get('company_info'),
                kwargs.get('applicant_info'),
                kwargs.get('style', 'professional'),
                kwargs.get('template', 'standard'),
                kwargs.get('customization_level', 'standard')
            )
        else:
            raise ValueError(f"Unknown operation: {operation}")
