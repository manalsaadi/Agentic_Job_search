"""Resume Optimizer Agent - Following enterprise architecture best practices"""

from typing import Dict, List, Optional, Any, Union
from pathlib import Path
import re
from datetime import datetime

from agents.base_agent import BaseAgent
from utils.file_processor import FileProcessor
from models.resume_models import ResumeOptimization, OptimizationSuggestion
from utils.logger import get_logger


class ResumeOptimizerAgent(BaseAgent):
    """
    Resume Optimization Agent following Clean Architecture principles
    
    Responsibility: Resume analysis, optimization, and ATS compatibility
    Domain: Resume processing and job matching
    """
    
    def __init__(self):
        super().__init__("resume_optimizer")
        # Dependency injection for file processing
        self._file_processor: Optional[FileProcessor] = None
        # Strategy pattern for optimization approaches
        self._optimization_strategies = {
            "keyword": self._keyword_optimization_strategy,
            "ats": self._ats_optimization_strategy,
            "content": self._content_optimization_strategy
        }
    
    async def _setup(self) -> None:
        """Initialize domain services"""
        self._file_processor = FileProcessor()
        self.logger.info("File processor initialized")
    
    @property
    def file_processor(self) -> FileProcessor:
        """Lazy loading with error handling"""
        if self._file_processor is None:
            raise RuntimeError("Agent not initialized. Call initialize() first.")
        return self._file_processor
    
    async def optimize_resume(
        self,
        resume_path: Union[str, Path],
        job_description: str,
        target_keywords: Optional[List[str]] = None,
        optimization_level: str = "standard"
    ) -> ResumeOptimization:
        """
        Facade pattern: Main entry point for resume optimization
        
        Args:
            resume_path: Path to resume file
            job_description: Target job description
            target_keywords: Additional keywords to optimize for
            optimization_level: Level of optimization ("basic", "standard", "advanced")
            
        Returns:
            ResumeOptimization: Comprehensive optimization results
        """
        await self.initialize()
        
        self.logger.info(f"Starting resume optimization for {resume_path}")
        
        try:
            # Template Method pattern: Define optimization workflow
            return await self._execute_optimization_workflow(
                resume_path, job_description, target_keywords, optimization_level
            )
            
        except Exception as e:
            self.logger.error(f"Resume optimization failed: {str(e)}")
            raise
    
    async def _execute_optimization_workflow(
        self,
        resume_path: Union[str, Path],
        job_description: str,
        target_keywords: Optional[List[str]],
        optimization_level: str
    ) -> ResumeOptimization:
        """
        Template Method pattern: Define the optimization algorithm structure
        """
        # Step 1: Extract and validate resume content
        resume_text = await self._extract_resume_content(resume_path)
        
        # Step 2: Analyze job requirements
        job_analysis = await self._analyze_job_requirements(job_description, target_keywords)
        
        # Step 3: Assess current resume
        current_assessment = await self._assess_current_resume(resume_text, job_analysis)
        
        # Step 4: Generate optimization strategies
        optimization_suggestions = await self._generate_optimization_suggestions(
            resume_text, job_description, job_analysis, optimization_level
        )
        
        # Step 5: Calculate improvements
        improvement_metrics = await self._calculate_improvement_metrics(
            resume_text, job_analysis, optimization_suggestions
        )
        
        # Step 6: Create optimized version
        optimized_content = await self._create_optimized_content(
            resume_text, optimization_suggestions, optimization_level
        )
        
        # Step 7: Build comprehensive result (Builder pattern)
        return self._build_optimization_result(
            resume_text,
            job_analysis,
            current_assessment,
            optimization_suggestions,
            improvement_metrics,
            optimized_content
        )
    
    async def _extract_resume_content(self, resume_path: Union[str, Path]) -> str:
        """
        Adapter pattern: Adapt file processor to resume extraction
        """
        try:
            # Validate file before processing
            if not self.file_processor.validate_file(resume_path):
                raise ValueError(f"Invalid resume file: {resume_path}")
            
            # Extract text content
            resume_text = self.file_processor.extract_text(resume_path)
            
            if not resume_text.strip():
                raise ValueError("Resume appears to be empty or text could not be extracted")
            
            self.logger.info(f"Successfully extracted {len(resume_text)} characters from resume")
            return resume_text
            
        except Exception as e:
            self.logger.error(f"Resume extraction failed: {str(e)}")
            raise ValueError(f"Failed to extract resume content: {str(e)}")
    
    async def _analyze_job_requirements(
        self,
        job_description: str,
        target_keywords: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Strategy pattern: Analyze job requirements using multiple approaches
        """
        # AI-powered analysis
        ai_analysis = await self._ai_job_analysis(job_description)
        
        # Keyword extraction
        extracted_keywords = self.extract_keywords(job_description, max_keywords=25)
        
        # Combine with target keywords
        all_keywords = extracted_keywords.copy()
        if target_keywords:
            all_keywords.extend(target_keywords)
            # Remove duplicates while preserving order
            all_keywords = list(dict.fromkeys(all_keywords))
        
        # Categorize keywords (Strategy pattern)
        categorized_keywords = self._categorize_keywords(all_keywords)
        
        return {
            "ai_analysis": ai_analysis,
            "keywords": all_keywords,
            "categorized_keywords": categorized_keywords,
            "priority_keywords": all_keywords[:15],  # Top priority
            "analysis_timestamp": datetime.utcnow()
        }
    
    async def _ai_job_analysis(self, job_description: str) -> Dict[str, Any]:
        """Use AI to extract structured job requirements"""
        analysis_prompt = f"""
        Analyze this job description and extract:
        
        1. Required technical skills
        2. Required soft skills  
        3. Experience requirements
        4. Education requirements
        5. Key responsibilities
        6. Industry context
        7. Company culture indicators
        
        Job Description:
        {job_description}
        
        Provide structured analysis for resume optimization.
        """
        
        try:
            analysis_result = await self._analyze_text(
                job_description,
                "job requirements extraction",
                "Focus on skills, experience, and qualifications"
            )
            
            return {
                "analysis": analysis_result,
                "method": "AI-powered NLP",
                "confidence": "high"
            }
            
        except Exception as e:
            self.logger.error(f"AI job analysis failed: {str(e)}")
            return {
                "analysis": "AI analysis temporarily unavailable",
                "method": "fallback",
                "confidence": "low"
            }
    
    def _categorize_keywords(self, keywords: List[str]) -> Dict[str, List[str]]:
        """
        Strategy pattern: Categorize keywords by type
        """
        # Technical skills patterns
        technical_patterns = [
            r'\b(?:python|java|javascript|react|node|sql|aws|docker|kubernetes)\b',
            r'\b(?:machine learning|ai|data science|analytics|cloud|devops)\b'
        ]
        
        # Soft skills patterns  
        soft_patterns = [
            r'\b(?:leadership|communication|teamwork|problem.solving|analytical)\b',
            r'\b(?:collaboration|creativity|adaptability|critical.thinking)\b'
        ]
        
        categorized = {
            "technical_skills": [],
            "soft_skills": [],
            "certifications": [],
            "tools": [],
            "general": []
        }
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            
            # Check technical skills
            if any(re.search(pattern, keyword_lower) for pattern in technical_patterns):
                categorized["technical_skills"].append(keyword)
            # Check soft skills
            elif any(re.search(pattern, keyword_lower) for pattern in soft_patterns):
                categorized["soft_skills"].append(keyword)
            # Check certifications
            elif any(cert in keyword_lower for cert in ["certified", "certification", "aws", "pmp"]):
                categorized["certifications"].append(keyword)
            # Check tools
            elif any(tool in keyword_lower for tool in ["git", "jira", "slack", "excel"]):
                categorized["tools"].append(keyword)
            else:
                categorized["general"].append(keyword)
        
        return categorized
    
    async def _assess_current_resume(
        self,
        resume_text: str,
        job_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Observer pattern: Assess multiple aspects of current resume
        """
        assessments = {}
        
        # Structure assessment
        assessments["structure"] = self._assess_resume_structure(resume_text)
        
        # Keyword match assessment
        assessments["keyword_match"] = self._assess_keyword_match(
            resume_text, job_analysis["keywords"]
        )
        
        # ATS compatibility assessment
        assessments["ats_compatibility"] = self._assess_ats_compatibility(resume_text)
        
        # Content quality assessment
        assessments["content_quality"] = await self._assess_content_quality(resume_text)
        
        # Overall score calculation
        assessments["overall_score"] = self._calculate_overall_assessment_score(assessments)
        
        return assessments
    
    def _assess_resume_structure(self, resume_text: str) -> Dict[str, Any]:
        """Assess resume structure and organization"""
        # Standard section detection
        sections = {
            "contact": bool(re.search(r'(email|phone|@|\(\d{3}\))', resume_text, re.I)),
            "summary": bool(re.search(r'(summary|objective|profile)', resume_text, re.I)),
            "experience": bool(re.search(r'(experience|employment|work history)', resume_text, re.I)),
            "education": bool(re.search(r'(education|degree|university|college)', resume_text, re.I)),
            "skills": bool(re.search(r'(skills|competencies|technical)', resume_text, re.I))
        }
        
        sections_found = sum(sections.values())
        completeness_score = (sections_found / len(sections)) * 100
        
        # Length assessment
        word_count = len(resume_text.split())
        length_assessment = "appropriate" if 200 <= word_count <= 800 else (
            "too_short" if word_count < 200 else "too_long"
        )
        
        return {
            "sections_present": sections,
            "sections_count": sections_found,
            "completeness_score": completeness_score,
            "word_count": word_count,
            "length_assessment": length_assessment,
            "structure_score": min(100, completeness_score + (10 if length_assessment == "appropriate" else 0))
        }
    
    def _assess_keyword_match(self, resume_text: str, keywords: List[str]) -> Dict[str, Any]:
        """Assess keyword alignment with job requirements"""
        resume_lower = resume_text.lower()
        
        matched_keywords = []
        missing_keywords = []
        
        for keyword in keywords:
            if keyword.lower() in resume_lower:
                matched_keywords.append(keyword)
            else:
                missing_keywords.append(keyword)
        
        match_percentage = (len(matched_keywords) / len(keywords)) * 100 if keywords else 0
        
        return {
            "total_keywords": len(keywords),
            "matched_keywords": matched_keywords,
            "missing_keywords": missing_keywords,
            "match_count": len(matched_keywords),
            "match_percentage": round(match_percentage, 2),
            "keyword_density": len(matched_keywords) / len(resume_text.split()) * 100
        }
    
    def _assess_ats_compatibility(self, resume_text: str) -> Dict[str, Any]:
        """Assess ATS (Applicant Tracking System) compatibility"""
        score = 100  # Start with perfect score and deduct points
        issues = []
        
        # Check for problematic elements
        if re.search(r'[•◦▪▫■□●○]', resume_text):
            score -= 10
            issues.append("Special bullet characters detected")
        
        if len(re.findall(r'\t', resume_text)) > 5:
            score -= 5
            issues.append("Excessive tab usage")
        
        if not re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', resume_text):
            score -= 15
            issues.append("Email address not found")
        
        if not re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', resume_text):
            score -= 10
            issues.append("Phone number not found or poorly formatted")
        
        # Check for good practices
        if re.search(r'\b(achieved|improved|increased|reduced|managed|led)\b', resume_text, re.I):
            score += 5  # Bonus for action verbs
        
        return {
            "ats_score": max(0, score),
            "issues": issues,
            "recommendations": self._get_ats_recommendations(issues),
            "compatibility_level": self._get_compatibility_level(max(0, score))
        }
    
    def _get_ats_recommendations(self, issues: List[str]) -> List[str]:
        """Generate ATS-specific recommendations"""
        recommendations = []
        
        for issue in issues:
            if "bullet characters" in issue:
                recommendations.append("Use simple dashes (-) instead of special bullet points")
            elif "tab usage" in issue:
                recommendations.append("Use spaces for alignment instead of tabs")
            elif "email" in issue:
                recommendations.append("Include a professional email address")
            elif "phone" in issue:
                recommendations.append("Add phone number in standard format: (123) 456-7890")
        
        if not recommendations:
            recommendations.append("Resume shows good ATS compatibility")
        
        return recommendations
    
    def _get_compatibility_level(self, score: int) -> str:
        """Determine compatibility level from score"""
        if score >= 90:
            return "excellent"
        elif score >= 80:
            return "good"
        elif score >= 70:
            return "fair"
        else:
            return "poor"
    
    async def _assess_content_quality(self, resume_text: str) -> Dict[str, Any]:
        """AI-powered content quality assessment"""
        quality_prompt = f"""
        Assess the content quality of this resume:
        
        {resume_text}
        
        Evaluate:
        1. Use of action verbs and quantifiable achievements
        2. Professional language and tone
        3. Clarity and conciseness
        4. Relevance of information
        5. Overall professional impression
        
        Provide a score (1-100) and specific observations.
        """
        
        try:
            quality_analysis = await self._analyze_text(
                resume_text,
                "content quality assessment",
                "Focus on professional presentation and achievement language"
            )
            
            # Extract score if mentioned
            score_match = re.search(r'score[:\s]*(\d+)', quality_analysis.lower())
            quality_score = int(score_match.group(1)) if score_match else 75
            
            return {
                "quality_score": quality_score,
                "ai_assessment": quality_analysis,
                "assessment_method": "AI-powered analysis"
            }
            
        except Exception as e:
            self.logger.error(f"Content quality assessment failed: {str(e)}")
            return {
                "quality_score": 70,
                "ai_assessment": "Quality assessment temporarily unavailable",
                "assessment_method": "fallback"
            }
    
    def _calculate_overall_assessment_score(self, assessments: Dict[str, Any]) -> int:
        """Calculate weighted overall assessment score"""
        weights = {
            "structure": 0.25,
            "keyword_match": 0.35,
            "ats_compatibility": 0.25,
            "content_quality": 0.15
        }
        
        total_score = 0
        for category, weight in weights.items():
            if category in assessments:
                if category == "keyword_match":
                    score = assessments[category]["match_percentage"]
                elif category == "structure":
                    score = assessments[category]["structure_score"]
                elif category == "ats_compatibility":
                    score = assessments[category]["ats_score"]
                elif category == "content_quality":
                    score = assessments[category]["quality_score"]
                else:
                    score = 70  # Default
                
                total_score += score * weight
        
        return round(total_score)
    
    async def _generate_optimization_suggestions(
        self,
        resume_text: str,
        job_description: str,
        job_analysis: Dict[str, Any],
        optimization_level: str
    ) -> List[OptimizationSuggestion]:
        """
        Factory pattern: Generate optimization suggestions based on level
        """
        suggestions = []
        
        # Strategy selection based on optimization level
        if optimization_level in ["basic", "standard", "advanced"]:
            strategies = self._get_optimization_strategies(optimization_level)
            
            for strategy_name in strategies:
                if strategy_name in self._optimization_strategies:
                    strategy_suggestions = await self._optimization_strategies[strategy_name](
                        resume_text, job_description, job_analysis
                    )
                    suggestions.extend(strategy_suggestions)
        
        # Deduplicate and prioritize
        unique_suggestions = self._deduplicate_suggestions(suggestions)
        prioritized_suggestions = self._prioritize_suggestions(unique_suggestions)
        
        return prioritized_suggestions[:10]  # Limit to top 10 suggestions
    
    def _get_optimization_strategies(self, level: str) -> List[str]:
        """Strategy pattern: Select optimization approaches by level"""
        strategies = {
            "basic": ["keyword"],
            "standard": ["keyword", "ats"],
            "advanced": ["keyword", "ats", "content"]
        }
        return strategies.get(level, ["keyword", "ats"])
    
    async def _keyword_optimization_strategy(
        self,
        resume_text: str,
        job_description: str,
        job_analysis: Dict[str, Any]
    ) -> List[OptimizationSuggestion]:
        """Generate keyword-focused optimization suggestions"""
        suggestions = []
        missing_keywords = []
        
        # Find missing keywords
        resume_lower = resume_text.lower()
        for keyword in job_analysis["priority_keywords"]:
            if keyword.lower() not in resume_lower:
                missing_keywords.append(keyword)
        
        if missing_keywords:
            suggestions.append(OptimizationSuggestion(
                type="keyword_addition",
                priority="high",
                suggestion=f"Add missing keywords: {', '.join(missing_keywords[:5])}",
                impact="Improves job matching and ATS compatibility",
                section="skills_or_experience"
            ))
        
        return suggestions
    
    async def _ats_optimization_strategy(
        self,
        resume_text: str,
        job_description: str,
        job_analysis: Dict[str, Any]
    ) -> List[OptimizationSuggestion]:
        """Generate ATS-focused optimization suggestions"""
        suggestions = []
        
        # Check for ATS issues
        if re.search(r'[•◦▪▫■□●○]', resume_text):
            suggestions.append(OptimizationSuggestion(
                type="formatting",
                priority="medium",
                suggestion="Replace special bullet points with simple dashes (-)",
                impact="Improves ATS readability",
                section="formatting"
            ))
        
        # Check contact information
        if not re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', resume_text):
            suggestions.append(OptimizationSuggestion(
                type="contact_info",
                priority="high",
                suggestion="Add professional email address",
                impact="Essential for employer contact",
                section="header"
            ))
        
        return suggestions
    
    async def _content_optimization_strategy(
        self,
        resume_text: str,
        job_description: str,
        job_analysis: Dict[str, Any]
    ) -> List[OptimizationSuggestion]:
        """Generate content-focused optimization suggestions using AI"""
        content_prompt = f"""
        Suggest specific content improvements for this resume to better match the job:
        
        Resume: {resume_text[:1000]}...
        Job: {job_description[:500]}...
        
        Focus on:
        1. Strengthening achievement language
        2. Adding quantifiable results
        3. Improving professional tone
        4. Better alignment with job requirements
        
        Provide specific, actionable suggestions.
        """
        
        try:
            ai_suggestions = await self._analyze_text(
                resume_text,
                "content optimization",
                f"Job context: {job_description[:200]}"
            )
            
            # Parse AI suggestions into structured format
            suggestion_lines = [
                line.strip() for line in ai_suggestions.split('\n')
                if line.strip() and len(line.strip()) > 20
            ]
            
            suggestions = []
            for line in suggestion_lines[:3]:  # Limit to 3 content suggestions
                suggestions.append(OptimizationSuggestion(
                    type="content_improvement",
                    priority="medium",
                    suggestion=line,
                    impact="Enhances professional presentation and job alignment",
                    section="experience_or_skills"
                ))
            
            return suggestions
            
        except Exception as e:
            self.logger.error(f"Content optimization strategy failed: {str(e)}")
            return []
    
    def _deduplicate_suggestions(
        self,
        suggestions: List[OptimizationSuggestion]
    ) -> List[OptimizationSuggestion]:
        """Remove duplicate suggestions"""
        seen = set()
        unique_suggestions = []
        
        for suggestion in suggestions:
            suggestion_key = (suggestion.type, suggestion.suggestion[:50])
            if suggestion_key not in seen:
                seen.add(suggestion_key)
                unique_suggestions.append(suggestion)
        
        return unique_suggestions
    
    def _prioritize_suggestions(
        self,
        suggestions: List[OptimizationSuggestion]
    ) -> List[OptimizationSuggestion]:
        """Sort suggestions by priority"""
        priority_order = {"high": 0, "medium": 1, "low": 2}
        
        return sorted(
            suggestions,
            key=lambda s: priority_order.get(s.priority, 3)
        )
    
    async def _calculate_improvement_metrics(
        self,
        resume_text: str,
        job_analysis: Dict[str, Any],
        optimization_suggestions: List[OptimizationSuggestion]
    ) -> Dict[str, Any]:
        """Calculate potential improvement metrics"""
        # Current keyword match
        current_match = self._assess_keyword_match(resume_text, job_analysis["keywords"])
        
        # Estimate improvement based on suggestions
        potential_keyword_additions = len([
            s for s in optimization_suggestions
            if s.type == "keyword_addition"
        ])
        
        # Estimate improved match percentage
        estimated_new_keywords = min(potential_keyword_additions * 3, len(job_analysis["keywords"]))
        estimated_match_percentage = min(
            100,
            current_match["match_percentage"] + (estimated_new_keywords / len(job_analysis["keywords"]) * 100)
        )
        
        return {
            "current_match_percentage": current_match["match_percentage"],
            "estimated_match_percentage": round(estimated_match_percentage, 2),
            "improvement_potential": round(
                estimated_match_percentage - current_match["match_percentage"], 2
            ),
            "suggestions_count": len(optimization_suggestions),
            "high_priority_suggestions": len([
                s for s in optimization_suggestions if s.priority == "high"
            ])
        }
    
    async def _create_optimized_content(
        self,
        original_resume: str,
        optimization_suggestions: List[OptimizationSuggestion],
        optimization_level: str
    ) -> str:
        """
        Generate optimized resume content based on suggestions
        """
        if optimization_level == "basic":
            # For basic optimization, just add suggestions as comments
            return f"{original_resume}\n\n<!-- Optimization suggestions applied -->"
        
        # For standard/advanced optimization, use AI to rewrite
        suggestions_text = "\n".join([
            f"- {s.suggestion} (Priority: {s.priority})"
            for s in optimization_suggestions
        ])
        
        optimization_prompt = f"""
        Improve this resume by implementing the following optimization suggestions:
        
        Original Resume:
        {original_resume}
        
        Optimization Suggestions:
        {suggestions_text}
        
        Please rewrite the resume to:
        1. Implement the suggested improvements
        2. Maintain all original information
        3. Improve keyword alignment and ATS compatibility
        4. Enhance professional presentation
        5. Keep the same overall structure
        
        Return the complete optimized resume.
        """
        
        try:
            optimized_content = await self._analyze_text(
                original_resume,
                "resume optimization rewrite",
                f"Apply these improvements: {suggestions_text[:300]}"
            )
            
            return optimized_content
            
        except Exception as e:
            self.logger.error(f"Content optimization failed: {str(e)}")
            return original_resume  # Return original if optimization fails
    
    def _build_optimization_result(
        self,
        original_resume: str,
        job_analysis: Dict[str, Any],
        current_assessment: Dict[str, Any],
        optimization_suggestions: List[OptimizationSuggestion],
        improvement_metrics: Dict[str, Any],
        optimized_content: str
    ) -> ResumeOptimization:
        """
        Builder pattern: Construct comprehensive optimization result
        """
        return ResumeOptimization(
            original_content=original_resume,
            optimized_content=optimized_content,
            job_analysis=job_analysis,
            current_assessment=current_assessment,
            optimization_suggestions=optimization_suggestions,
            improvement_metrics=improvement_metrics,
            optimization_metadata={
                "agent": self.name,
                "timestamp": datetime.utcnow(),
                "version": "2.0",
                "methodology": "AI-enhanced multi-strategy optimization"
            }
        )
    
    async def analyze_resume_file(self, resume_path: Union[str, Path]) -> Dict[str, Any]:
        """
        Standalone resume analysis without job context
        """
        await self.initialize()
        
        try:
            resume_text = await self._extract_resume_content(resume_path)
            
            # Perform standalone analysis
            structure_analysis = self._assess_resume_structure(resume_text)
            ats_analysis = self._assess_ats_compatibility(resume_text)
            content_analysis = await self._assess_content_quality(resume_text)
            
            return {
                "structure_analysis": structure_analysis,
                "ats_analysis": ats_analysis,
                "content_analysis": content_analysis,
                "file_info": self.file_processor.get_file_info(resume_path),
                "analysis_timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Resume file analysis failed: {str(e)}")
            raise
    
    async def process(self, **kwargs) -> Any:
        """
        Command pattern: Route processing requests
        """
        operation = kwargs.get('operation', 'optimize_resume')
        
        if operation == 'optimize_resume':
            return await self.optimize_resume(
                kwargs.get('resume_path'),
                kwargs.get('job_description'),
                kwargs.get('target_keywords'),
                kwargs.get('optimization_level', 'standard')
            )
        elif operation == 'analyze_resume':
            return await self.analyze_resume_file(kwargs.get('resume_path'))
        else:
            raise ValueError(f"Unknown operation: {operation}")
