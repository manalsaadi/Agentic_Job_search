"""ATS Optimizer Agent - Following enterprise architecture best practices"""

from typing import Dict, List, Optional, Any, Union
from pathlib import Path
import re
from datetime import datetime
from enum import Enum

from agents.base_agent import BaseAgent
from models.ats_models import ATSAnalysis, ATSRecommendation, CompatibilityLevel
from utils.file_processor import FileProcessor
from utils.logger import get_logger


class ATSCheckerType(Enum):
    """ATS checker types for Strategy pattern"""
    BASIC = "basic"
    ADVANCED = "advanced"
    INDUSTRY_SPECIFIC = "industry_specific"


class ATSOptimizerAgent(BaseAgent):
    """
    ATS Optimizer Agent following Clean Architecture principles
    
    Responsibility: ATS compatibility analysis and optimization recommendations
    Domain: Resume formatting and applicant tracking system compatibility
    """
    
    def __init__(self):
        super().__init__("ats_optimizer")
        # Strategy pattern for different ATS analysis approaches
        self._analysis_strategies = {
            ATSCheckerType.BASIC: self._basic_ats_analysis,
            ATSCheckerType.ADVANCED: self._advanced_ats_analysis,
            ATSCheckerType.INDUSTRY_SPECIFIC: self._industry_specific_analysis
        }
        # Observer pattern for multiple compatibility checks
        self._compatibility_checks = [
            self._check_formatting_compatibility,
            self._check_section_structure,
            self._check_contact_information,
            self._check_keyword_optimization,
            self._check_file_format_compatibility,
            self._check_font_and_styling,
            self._check_content_structure
        ]
        # Dependency injection
        self._file_processor: Optional[FileProcessor] = None
    
    async def _setup(self) -> None:
        """Initialize domain services"""
        self._file_processor = FileProcessor()
        self.logger.info("File processor initialized for ATS analysis")
    
    @property
    def file_processor(self) -> FileProcessor:
        """Lazy loading with error handling"""
        if self._file_processor is None:
            raise RuntimeError("Agent not initialized. Call initialize() first.")
        return self._file_processor
    
    async def analyze_ats_compatibility(
        self,
        document_path: Union[str, Path],
        analysis_type: ATSCheckerType = ATSCheckerType.ADVANCED,
        job_description: Optional[str] = None,
        target_industry: Optional[str] = None
    ) -> ATSAnalysis:
        """
        Facade pattern: Main entry point for comprehensive ATS analysis
        
        Args:
            document_path: Path to document file (resume/CV)
            analysis_type: Type of ATS analysis to perform
            job_description: Target job description for keyword analysis
            target_industry: Industry context for specialized analysis
            
        Returns:
            ATSAnalysis: Comprehensive ATS compatibility analysis
        """
        await self.initialize()
        
        self.logger.info(f"Starting ATS analysis with {analysis_type.value} approach")
        
        try:
            # Template Method pattern: Define analysis workflow
            return await self._execute_analysis_workflow(
                document_path, analysis_type, job_description, target_industry
            )
            
        except Exception as e:
            self.logger.error(f"ATS analysis failed: {str(e)}")
            raise
    
    async def _execute_analysis_workflow(
        self,
        document_path: Union[str, Path],
        analysis_type: ATSCheckerType,
        job_description: Optional[str],
        target_industry: Optional[str]
    ) -> ATSAnalysis:
        """
        Template Method pattern: Define the ATS analysis algorithm structure
        """
        # Step 1: Extract and validate document content
        document_content = await self._extract_document_content(document_path)
        
        # Step 2: Perform comprehensive compatibility analysis
        compatibility_results = await self._perform_compatibility_analysis(
            document_content, analysis_type, job_description
        )
        
        # Step 3: Calculate overall ATS score
        overall_score = self._calculate_overall_ats_score(compatibility_results)
        
        # Step 4: Generate optimization recommendations
        recommendations = await self._generate_optimization_recommendations(
            compatibility_results, document_content, job_description, target_industry
        )
        
        # Step 5: Perform industry-specific analysis if requested
        industry_insights = await self._perform_industry_analysis(
            document_content, target_industry, compatibility_results
        ) if target_industry else None
        
        # Step 6: Build comprehensive analysis result (Builder pattern)
        return self._build_ats_analysis_result(
            document_content, compatibility_results, overall_score,
            recommendations, industry_insights, analysis_type
        )
    
    async def _extract_document_content(self, document_path: Union[str, Path]) -> str:
        """
        Adapter pattern: Extract document content with validation
        """
        try:
            # Validate file before processing
            if not self.file_processor.validate_file(document_path):
                raise ValueError(f"Invalid document file: {document_path}")
            
            # Extract text content
            document_content = self.file_processor.extract_text(document_path)
            
            if not document_content.strip():
                raise ValueError("Document appears to be empty or text could not be extracted")
            
            self.logger.info(f"Successfully extracted {len(document_content)} characters from document")
            return document_content
            
        except Exception as e:
            self.logger.error(f"Document extraction failed: {str(e)}")
            raise ValueError(f"Failed to extract document content: {str(e)}")
    
    async def _perform_compatibility_analysis(
        self,
        document_content: str,
        analysis_type: ATSCheckerType,
        job_description: Optional[str]
    ) -> Dict[str, Any]:
        """
        Strategy pattern: Perform analysis based on selected strategy
        """
        # Select and execute appropriate analysis strategy
        analysis_strategy = self._analysis_strategies[analysis_type]
        
        # Perform base compatibility checks (Observer pattern)
        compatibility_results = {}
        
        for check_function in self._compatibility_checks:
            check_name = check_function.__name__.replace('_check_', '').replace('_', ' ').title()
            try:
                check_result = await check_function(document_content, job_description)
                compatibility_results[check_name] = check_result
                self.logger.debug(f"Completed {check_name} check")
            except Exception as e:
                self.logger.error(f"{check_name} check failed: {str(e)}")
                compatibility_results[check_name] = {
                    "status": "error",
                    "message": f"Check failed: {str(e)}"
                }
        
        # Execute selected strategy for additional analysis
        strategy_results = await analysis_strategy(document_content, job_description)
        compatibility_results.update(strategy_results)
        
        return compatibility_results
    
    async def _check_formatting_compatibility(
        self,
        document_content: str,
        job_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check document formatting for ATS compatibility"""
        issues = []
        score = 100
        
        # Check for problematic special characters
        special_chars = re.findall(r'[•◦▪▫■□●○★☆◆◇♦♢▲△▼▽◄►◅▻]', document_content)
        if special_chars:
            unique_chars = set(special_chars)
            score -= len(unique_chars) * 5
            issues.append(f"Contains {len(special_chars)} special bullet characters: {', '.join(unique_chars)}")
        
        # Check for excessive tab usage
        tab_count = document_content.count('\t')
        if tab_count > 10:
            score -= 10
            issues.append(f"Excessive tab usage ({tab_count} tabs) - may cause alignment issues")
        
        # Check for table-like structures (multiple consecutive tabs/spaces)
        table_patterns = len(re.findall(r'\t{2,}|\s{5,}', document_content))
        if table_patterns > 5:
            score -= 15
            issues.append("Appears to contain table structures - may not parse correctly")
        
        # Check for image placeholders or special formatting
        image_indicators = len(re.findall(r'(?i)(?:image|picture|photo|graphic|chart|table)', document_content))
        if image_indicators > 3:
            score -= 5
            issues.append("May contain images or graphics - ensure they have alt text")
        
        return {
            "score": max(0, score),
            "issues": issues,
            "special_chars_count": len(special_chars),
            "tab_count": tab_count,
            "table_patterns": table_patterns,
            "status": "good" if score >= 80 else "needs_improvement"
        }
    
    async def _check_section_structure(
        self,
        document_content: str,
        job_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check document section structure and organization"""
        # Define standard section patterns
        section_patterns = {
            "contact_info": [
                r'(?i)(?:contact|personal)?\s*(?:information|details?)?',
                r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
                r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
            ],
            "summary": [
                r'(?i)(?:professional\s+)?(?:summary|profile|objective|overview)',
                r'(?i)career\s+(?:objective|summary|goal)'
            ],
            "experience": [
                r'(?i)(?:work\s+)?(?:experience|employment|history)',
                r'(?i)professional\s+(?:background|experience)'
            ],
            "education": [
                r'(?i)education(?:al\s+background)?',
                r'(?i)(?:academic|educational)\s+(?:qualifications|background)'
            ],
            "skills": [
                r'(?i)(?:technical\s+)?skills?',
                r'(?i)(?:core\s+)?(?:competencies|abilities)',
                r'(?i)(?:technologies|tools)'
            ],
            "certifications": [
                r'(?i)certifications?',
                r'(?i)(?:professional\s+)?(?:credentials|licenses)'
            ]
        }
        
        sections_found = {}
        section_scores = {}
        
        for section_name, patterns in section_patterns.items():
            found = False
            for pattern in patterns:
                if re.search(pattern, document_content):
                    found = True
                    break
            
            sections_found[section_name] = found
            section_scores[section_name] = 10 if found else 0
        
        # Calculate structure score
        essential_sections = ["contact_info", "experience", "education", "skills"]
        essential_found = sum(1 for section in essential_sections if sections_found[section])
        structure_score = (essential_found / len(essential_sections)) * 100
        
        # Check section ordering
        section_order_score = self._assess_section_ordering(document_content)
        
        return {
            "sections_found": sections_found,
            "section_scores": section_scores,
            "structure_score": structure_score,
            "section_order_score": section_order_score,
            "essential_sections_found": essential_found,
            "total_sections_found": sum(sections_found.values()),
            "status": "good" if structure_score >= 75 else "needs_improvement"
        }
    
    def _assess_section_ordering(self, document_content: str) -> int:
        """Assess the logical ordering of sections"""
        # Preferred order: Contact -> Summary -> Experience -> Education -> Skills
        lines = document_content.lower().split('\n')
        
        section_positions = {}
        
        # Find approximate positions of key sections
        for i, line in enumerate(lines):
            if re.search(r'(?:summary|profile|objective)', line):
                section_positions['summary'] = i
            elif re.search(r'(?:experience|employment)', line):
                section_positions['experience'] = i
            elif re.search(r'education', line):
                section_positions['education'] = i
            elif re.search(r'skills?', line):
                section_positions['skills'] = i
        
        # Check if ordering is logical
        expected_order = ['summary', 'experience', 'education', 'skills']
        actual_positions = []
        
        for section in expected_order:
            if section in section_positions:
                actual_positions.append((section, section_positions[section]))
        
        # Score based on correct ordering
        correct_order = 0
        for i in range(len(actual_positions) - 1):
            if actual_positions[i][1] < actual_positions[i + 1][1]:
                correct_order += 1
        
        if len(actual_positions) <= 1:
            return 80  # Default score if not enough sections to judge
        
        order_score = (correct_order / (len(actual_positions) - 1)) * 100
        return int(order_score)
    
    async def _check_contact_information(
        self,
        document_content: str,
        job_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check contact information completeness and format"""
        contact_elements = {}
        score = 100
        issues = []
        
        # Email check
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_matches = re.findall(email_pattern, document_content)
        if email_matches:
            contact_elements["email"] = email_matches[0]
            # Check for professional email
            if any(domain in email_matches[0].lower() for domain in ['gmail', 'yahoo', 'hotmail']):
                score -= 5  # Minor deduction for personal email domains
        else:
            contact_elements["email"] = None
            score -= 20
            issues.append("No email address found")
        
        # Phone number check
        phone_pattern = r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}'
        phone_matches = re.findall(phone_pattern, document_content)
        if phone_matches:
            contact_elements["phone"] = phone_matches[0]
        else:
            contact_elements["phone"] = None
            score -= 15
            issues.append("No phone number found")
        
        # Location check (City, State format)
        location_pattern = r'\b[A-Z][a-z]+,\s*[A-Z]{2}\b'
        location_matches = re.findall(location_pattern, document_content)
        if location_matches:
            contact_elements["location"] = location_matches[0]
        else:
            contact_elements["location"] = None
            score -= 10
            issues.append("No clear location (City, State) found")
        
        # LinkedIn profile check
        linkedin_pattern = r'(?i)linkedin\.com/in/[\w\-]+'
        linkedin_matches = re.findall(linkedin_pattern, document_content)
        if linkedin_matches:
            contact_elements["linkedin"] = linkedin_matches[0]
            score += 5  # Bonus for LinkedIn profile
        else:
            contact_elements["linkedin"] = None
        
        return {
            "score": max(0, score),
            "contact_elements": contact_elements,
            "issues": issues,
            "completeness": len([v for v in contact_elements.values() if v is not None]),
            "status": "good" if score >= 75 else "needs_improvement"
        }
    
    async def _check_keyword_optimization(
        self,
        document_content: str,
        job_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check keyword alignment and optimization"""
        if not job_description:
            return {
                "score": 50,  # Neutral score without job context
                "job_keywords": [],
                "matched_keywords": [],
                "missing_keywords": [],
                "keyword_density": 0,
                "status": "no_job_description",
                "message": "Cannot assess keyword optimization without job description"
            }
        
        # Extract keywords from job description
        job_keywords = self.extract_keywords(job_description, max_keywords=20)
        
        # Check keyword presence in document
        document_lower = document_content.lower()
        matched_keywords = []
        missing_keywords = []
        
        for keyword in job_keywords:
            if keyword.lower() in document_lower:
                matched_keywords.append(keyword)
            else:
                missing_keywords.append(keyword)
        
        # Calculate keyword density and match score
        match_percentage = (len(matched_keywords) / len(job_keywords)) * 100 if job_keywords else 0
        keyword_density = len(matched_keywords) / len(document_content.split()) * 100
        
        # Score based on keyword alignment
        keyword_score = min(95, match_percentage + (10 if keyword_density > 2 else 0))
        
        return {
            "score": keyword_score,
            "job_keywords": job_keywords,
            "matched_keywords": matched_keywords,
            "missing_keywords": missing_keywords,
            "match_percentage": round(match_percentage, 2),
            "keyword_density": round(keyword_density, 2),
            "status": "good" if keyword_score >= 70 else "needs_improvement"
        }
    
    async def _check_file_format_compatibility(
        self,
        document_content: str,
        job_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check file format and encoding compatibility"""
        # Since we're working with extracted text, we'll check for encoding issues
        issues = []
        score = 100
        
        # Check for encoding issues (special characters that might not parse well)
        encoding_issues = len(re.findall(r'[^\x00-\x7F]', document_content))
        if encoding_issues > 20:
            score -= 10
            issues.append(f"Contains {encoding_issues} non-ASCII characters - may cause parsing issues")
        
        # Check for length (ATS systems may have limits)
        word_count = len(document_content.split())
        if word_count > 1500:
            score -= 5
            issues.append("Document may be too long - consider condensing to under 1500 words")
        elif word_count < 200:
            score -= 15
            issues.append("Document may be too short - ensure all relevant information is included")
        
        # Check for proper line breaks and formatting
        line_count = len(document_content.split('\n'))
        if line_count < 10:
            score -= 10
            issues.append("Document may lack proper formatting or section breaks")
        
        return {
            "score": max(0, score),
            "issues": issues,
            "word_count": word_count,
            "line_count": line_count,
            "encoding_issues": encoding_issues,
            "status": "good" if score >= 85 else "needs_improvement"
        }
    
    async def _check_font_and_styling(
        self,
        document_content: str,
        job_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check font and styling compatibility (text analysis)"""
        issues = []
        score = 100
        
        # Check for excessive capitalization
        caps_ratio = len(re.findall(r'[A-Z]', document_content)) / len(document_content)
        if caps_ratio > 0.15:
            score -= 10
            issues.append("Excessive capitalization detected - may indicate formatting issues")
        
        # Check for consistent spacing
        irregular_spacing = len(re.findall(r'\s{3,}', document_content))
        if irregular_spacing > 10:
            score -= 5
            issues.append("Irregular spacing detected - ensure consistent formatting")
        
        # Check for bold/italic indicators (if preserved in text)
        formatting_indicators = len(re.findall(r'\*\*.*?\*\*|__.*?__|_.*?_|\*.*?\*', document_content))
        if formatting_indicators > 0:
            score += 5  # Bonus for maintaining formatting structure
        
        return {
            "score": max(0, score),
            "issues": issues,
            "caps_ratio": round(caps_ratio, 3),
            "irregular_spacing": irregular_spacing,
            "formatting_indicators": formatting_indicators,
            "status": "good" if score >= 85 else "acceptable"
        }
    
    async def _check_content_structure(
        self,
        document_content: str,
        job_description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Check content structure and quality"""
        issues = []
        score = 100
        
        # Check for bullet points or structured lists
        bullet_patterns = len(re.findall(r'^\s*[-•*]\s', document_content, re.MULTILINE))
        if bullet_patterns < 5:
            score -= 10
            issues.append("Few or no bullet points - consider using lists for achievements")
        
        # Check for quantifiable achievements (numbers, percentages, etc.)
        quantifiable_achievements = len(re.findall(r'\d+[%$]?|\$\d+|increased|decreased|improved|reduced', document_content, re.I))
        if quantifiable_achievements < 3:
            score -= 15
            issues.append("Few quantifiable achievements - add specific numbers and results")
        else:
            score += 5  # Bonus for quantifiable content
        
        # Check for action verbs (good for ATS and readability)
        action_verbs = len(re.findall(r'\b(?:achieved|managed|led|developed|implemented|created|improved|increased|reduced)\b', document_content, re.I))
        if action_verbs < 5:
            score -= 10
            issues.append("Few action verbs - start bullet points with strong action words")
        
        return {
            "score": max(0, score),
            "issues": issues,
            "bullet_patterns": bullet_patterns,
            "quantifiable_achievements": quantifiable_achievements,
            "action_verbs": action_verbs,
            "status": "good" if score >= 80 else "needs_improvement"
        }
    
    async def _basic_ats_analysis(
        self,
        document_content: str,
        job_description: Optional[str]
    ) -> Dict[str, Any]:
        """Basic ATS analysis strategy"""
        return {
            "analysis_type": "basic",
            "focus": "Essential ATS compatibility elements",
            "additional_checks": []
        }
    
    async def _advanced_ats_analysis(
        self,
        document_content: str,
        job_description: Optional[str]
    ) -> Dict[str, Any]:
        """Advanced ATS analysis strategy with AI insights"""
        advanced_analysis = {
            "analysis_type": "advanced",
            "focus": "Comprehensive compatibility with AI-powered insights"
        }
        
        # AI-powered content analysis
        if job_description:
            ai_analysis = await self._ai_ats_analysis(document_content, job_description)
            advanced_analysis["ai_insights"] = ai_analysis
        
        # Advanced keyword analysis
        advanced_keywords = await self._advanced_keyword_analysis(document_content, job_description)
        advanced_analysis["advanced_keywords"] = advanced_keywords
        
        return advanced_analysis
    
    async def _industry_specific_analysis(
        self,
        document_content: str,
        job_description: Optional[str]
    ) -> Dict[str, Any]:
        """Industry-specific ATS analysis strategy"""
        return {
            "analysis_type": "industry_specific",
            "focus": "Industry-tailored ATS optimization",
            "industry_insights": "Industry-specific analysis would be implemented here"
        }
    
    async def _ai_ats_analysis(
        self,
        document_content: str,
        job_description: str
    ) -> Dict[str, Any]:
        """AI-powered ATS compatibility analysis"""
        analysis_prompt = f"""
        Analyze this resume for ATS (Applicant Tracking System) compatibility:
        
        Resume Content:
        {document_content[:1500]}...
        
        Job Description Context:
        {job_description[:800]}...
        
        Assess:
        1. Content alignment with job requirements
        2. Professional language and tone
        3. Section organization and clarity
        4. Achievement quantification and impact
        5. Industry-specific terminology usage
        6. Overall professional presentation
        
        Provide specific recommendations for ATS optimization.
        """
        
        try:
            ai_analysis = await self._analyze_text(
                document_content,
                "ATS compatibility analysis",
                f"Job context: {job_description[:200] if job_description else 'No job context'}"
            )
            
            return {
                "analysis": ai_analysis,
                "confidence": "high",
                "method": "AI-powered analysis"
            }
            
        except Exception as e:
            self.logger.error(f"AI ATS analysis failed: {str(e)}")
            return {
                "analysis": "AI analysis temporarily unavailable",
                "confidence": "low",
                "method": "fallback"
            }
    
    async def _advanced_keyword_analysis(
        self,
        document_content: str,
        job_description: Optional[str]
    ) -> Dict[str, Any]:
        """Advanced keyword analysis with context and weighting"""
        if not job_description:
            return {"message": "No job description provided for advanced keyword analysis"}
        
        # Extract and categorize keywords
        job_keywords = self.extract_keywords(job_description, max_keywords=30)
        
        # Analyze keyword context and importance
        keyword_analysis = {}
        
        for keyword in job_keywords:
            # Check keyword frequency and context
            keyword_lower = keyword.lower()
            document_lower = document_content.lower()
            
            # Count occurrences
            occurrences = document_lower.count(keyword_lower)
            
            # Check context (is it in a relevant section?)
            in_skills_section = bool(re.search(
                rf'(?i)skills?[^.]*{re.escape(keyword_lower)}',
                document_content
            ))
            in_experience_section = bool(re.search(
                rf'(?i)experience[^.]*{re.escape(keyword_lower)}',
                document_content
            ))
            
            keyword_analysis[keyword] = {
                "occurrences": occurrences,
                "in_skills_section": in_skills_section,
                "in_experience_section": in_experience_section,
                "importance_score": occurrences + (5 if in_skills_section else 0) + (3 if in_experience_section else 0)
            }
        
        return {
            "total_keywords_analyzed": len(job_keywords),
            "keyword_details": keyword_analysis,
            "high_importance_keywords": [
                k for k, v in keyword_analysis.items() 
                if v["importance_score"] >= 5
            ],
            "missing_important_keywords": [
                k for k, v in keyword_analysis.items() 
                if v["occurrences"] == 0 and k in job_keywords[:10]  # Top 10 keywords
            ]
        }
    
    def _calculate_overall_ats_score(self, compatibility_results: Dict[str, Any]) -> int:
        """
        Calculate weighted overall ATS score
        """
        # Define weights for different aspects
        weights = {
            "Formatting Compatibility": 0.20,
            "Section Structure": 0.25,
            "Contact Information": 0.15,
            "Keyword Optimization": 0.25,
            "File Format Compatibility": 0.10,
            "Content Structure": 0.05
        }
        
        total_score = 0
        total_weight = 0
        
        for aspect, weight in weights.items():
            if aspect in compatibility_results and "score" in compatibility_results[aspect]:
                score = compatibility_results[aspect]["score"]
                total_score += score * weight
                total_weight += weight
        
        # Calculate weighted average
        if total_weight > 0:
            overall_score = total_score / total_weight
        else:
            overall_score = 50  # Default fallback score
        
        return round(overall_score)
    
    async def _generate_optimization_recommendations(
        self,
        compatibility_results: Dict[str, Any],
        document_content: str,
        job_description: Optional[str],
        target_industry: Optional[str]
    ) -> List[ATSRecommendation]:
        """
        Factory pattern: Generate optimization recommendations
        """
        recommendations = []
        
        # Generate recommendations based on compatibility results
        for aspect, results in compatibility_results.items():
            if isinstance(results, dict) and "issues" in results:
                for issue in results["issues"]:
                    priority = self._determine_recommendation_priority(issue, results.get("score", 50))
                    recommendation = ATSRecommendation(
                        category=aspect,
                        priority=priority,
                        issue=issue,
                        recommendation=self._generate_specific_recommendation(issue, aspect),
                        impact="Improves ATS parsing and compatibility"
                    )
                    recommendations.append(recommendation)
        
        # Add job-specific recommendations if job description provided
        if job_description:
            job_specific_recommendations = await self._generate_job_specific_recommendations(
                document_content, job_description
            )
            recommendations.extend(job_specific_recommendations)
        
        # Sort by priority and limit
        recommendations.sort(key=lambda x: {"high": 3, "medium": 2, "low": 1}[x.priority], reverse=True)
        return recommendations[:15]  # Limit to top 15 recommendations
    
    def _determine_recommendation_priority(self, issue: str, score: int) -> str:
        """Determine priority based on issue type and score"""
        high_priority_keywords = ["missing", "no email", "no phone", "excessive", "table structures"]
        medium_priority_keywords = ["few", "irregular", "may contain", "too many"]
        
        if score < 60 or any(keyword in issue.lower() for keyword in high_priority_keywords):
            return "high"
        elif score < 80 or any(keyword in issue.lower() for keyword in medium_priority_keywords):
            return "medium"
        else:
            return "low"
    
    def _generate_specific_recommendation(self, issue: str, category: str) -> str:
        """Generate specific recommendation based on issue and category"""
        recommendation_map = {
            "special bullet characters": "Replace special bullet points with simple dashes (-) or asterisks (*)",
            "excessive tab usage": "Use consistent spacing instead of tabs for alignment",
            "table structures": "Convert tables to simple text format with clear section headers",
            "no email": "Add a professional email address in the contact section",
            "no phone": "Include a phone number in standard format (xxx) xxx-xxxx",
            "missing": "Add the missing section with relevant information",
            "few quantifiable": "Add specific numbers, percentages, and measurable achievements",
            "few action verbs": "Start bullet points with strong action verbs (achieved, managed, led, etc.)"
        }
        
        for key, recommendation in recommendation_map.items():
            if key in issue.lower():
                return recommendation
        
        # Default recommendation
        return f"Address the identified issue in {category} to improve ATS compatibility"
    
    async def _generate_job_specific_recommendations(
        self,
        document_content: str,
        job_description: str
    ) -> List[ATSRecommendation]:
        """Generate recommendations specific to the target job"""
        recommendations = []
        
        # Analyze keyword gaps
        job_keywords = self.extract_keywords(job_description, max_keywords=15)
        document_lower = document_content.lower()
        
        missing_keywords = [kw for kw in job_keywords if kw.lower() not in document_lower]
        
        if missing_keywords:
            for keyword in missing_keywords[:5]:  # Top 5 missing keywords
                recommendations.append(ATSRecommendation(
                    category="Keyword Optimization",
                    priority="high",
                    issue=f"Missing important keyword: {keyword}",
                    recommendation=f"Include '{keyword}' in your skills or experience sections",
                    impact="Increases keyword match score and job relevance"
                ))
        
        return recommendations
    
    async def _perform_industry_analysis(
        self,
        document_content: str,
        target_industry: str,
        compatibility_results: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        """Perform industry-specific ATS analysis"""
        industry_analysis = {
            "target_industry": target_industry,
            "industry_score": 75,  # Default industry compatibility score
            "industry_recommendations": []
        }
        
        # Industry-specific keyword analysis
        industry_keywords = self._get_industry_keywords(target_industry)
        
        if industry_keywords:
            document_lower = document_content.lower()
            matched_industry_keywords = [
                kw for kw in industry_keywords 
                if kw.lower() in document_lower
            ]
            
            industry_match_percentage = (len(matched_industry_keywords) / len(industry_keywords)) * 100
            industry_analysis["industry_match_percentage"] = round(industry_match_percentage, 2)
            industry_analysis["matched_industry_keywords"] = matched_industry_keywords
            industry_analysis["missing_industry_keywords"] = [
                kw for kw in industry_keywords 
                if kw.lower() not in document_lower
            ]
            
            # Adjust industry score based on keyword match
            industry_analysis["industry_score"] = min(95, 50 + industry_match_percentage / 2)
        
        return industry_analysis
    
    def _get_industry_keywords(self, industry: str) -> List[str]:
        """Get industry-specific keywords"""
        industry_keywords = {
            "technology": ["software", "development", "programming", "agile", "cloud", "API", "database"],
            "healthcare": ["patient care", "medical", "clinical", "healthcare", "treatment", "diagnosis"],
            "finance": ["financial", "analysis", "risk", "compliance", "investment", "portfolio", "banking"],
            "marketing": ["campaign", "digital marketing", "SEO", "analytics", "brand", "content", "social media"],
            "sales": ["revenue", "pipeline", "CRM", "client relationships", "quota", "negotiation", "closing"]
        }
        
        return industry_keywords.get(industry.lower(), [])
    
    def _build_ats_analysis_result(
        self,
        document_content: str,
        compatibility_results: Dict[str, Any],
        overall_score: int,
        recommendations: List[ATSRecommendation],
        industry_insights: Optional[Dict[str, Any]],
        analysis_type: ATSCheckerType
    ) -> ATSAnalysis:
        """
        Builder pattern: Construct comprehensive ATS analysis result
        """
        # Determine compatibility level
        if overall_score >= 85:
            compatibility_level = CompatibilityLevel.EXCELLENT
        elif overall_score >= 75:
            compatibility_level = CompatibilityLevel.GOOD
        elif overall_score >= 60:
            compatibility_level = CompatibilityLevel.FAIR
        else:
            compatibility_level = CompatibilityLevel.POOR
        
        return ATSAnalysis(
            overall_score=overall_score,
            compatibility_level=compatibility_level,
            compatibility_results=compatibility_results,
            recommendations=recommendations,
            industry_insights=industry_insights,
            analysis_metadata={
                "analysis_type": analysis_type.value,
                "document_length": len(document_content),
                "word_count": len(document_content.split()),
                "agent": self.name,
                "timestamp": datetime.utcnow(),
                "version": "2.0"
            }
        )
    
    async def process(self, **kwargs) -> Any:
        """
        Command pattern: Route processing requests
        """
        operation = kwargs.get('operation', 'analyze_ats_compatibility')
        
        if operation == 'analyze_ats_compatibility':
            return await self.analyze_ats_compatibility(
                kwargs.get('document_path'),
                kwargs.get('analysis_type', ATSCheckerType.ADVANCED),
                kwargs.get('job_description'),
                kwargs.get('target_industry')
            )
        else:
            raise ValueError(f"Unknown operation: {operation}")
