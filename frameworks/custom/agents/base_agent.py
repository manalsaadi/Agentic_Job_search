"""Base agent class following software architecture best practices"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from datetime import datetime
from config.settings import settings
from utils.logger import get_logger
from utils.free_llm_client import free_llm_manager


class BaseAgent(ABC):
    """
    Abstract base class for all AI agents following SOLID principles
    
    Single Responsibility: Agent coordination and LLM communication
    Open/Closed: Extensible via inheritance, closed for modification
    Liskov Substitution: All agents can be used interchangeably
    Interface Segregation: Clean, focused interface
    Dependency Inversion: Depends on abstractions, not concretions
    """
    
    def __init__(self, name: str):
        self.name = name
        self.logger = get_logger(f"agent.{name}")
        self.llm_manager = free_llm_manager
        self.model = getattr(settings, 'DEFAULT_LLM_MODEL', 'gemini-1.5-flash')
        self.max_tokens = getattr(settings, 'DEFAULT_MAX_TOKENS', 2000)
        self._is_initialized = False
    
    async def initialize(self) -> None:
        """Initialize the agent (Template Method pattern)"""
        if not self._is_initialized:
            await self._setup()
            self._is_initialized = True
            self.logger.info(f"Agent {self.name} initialized")
    
    async def _setup(self) -> None:
        """Hook for subclass initialization"""
        pass
    
    async def _call_llm(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Template Method for LLM communication
        Provides consistent error handling and logging
        """
        try:
            response = await self.llm_manager.generate_text(
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens or self.max_tokens
            )
            return response
        except Exception as e:
            self.logger.error(f"LLM API call failed: {str(e)}")
            return self._get_fallback_response(e)
    
    def _get_fallback_response(self, error: Exception) -> str:
        """Strategy pattern for error handling"""
        return f"Service temporarily unavailable. Please try again later."
    
    async def _analyze_text(
        self,
        text: str,
        analysis_type: str,
        additional_context: Optional[str] = None
    ) -> str:
        """
        Command pattern for text analysis
        Encapsulates analysis requests
        """
        prompt = self._build_analysis_prompt(text, analysis_type, additional_context)
        messages = [
            {"role": "system", "content": f"You are an expert AI agent specialized in {analysis_type}."},
            {"role": "user", "content": prompt}
        ]
        return await self._call_llm(messages)
    
    def _build_analysis_prompt(
        self,
        text: str,
        analysis_type: str,
        additional_context: Optional[str] = None
    ) -> str:
        """Builder pattern for prompt construction"""
        prompt_parts = [
            f"Please analyze the following text for {analysis_type}."
        ]
        
        if additional_context:
            prompt_parts.append(f"Additional context: {additional_context}")
        
        prompt_parts.extend([
            f"Text to analyze:",
            text,
            "Please provide a detailed analysis."
        ])
        
        return "\n\n".join(prompt_parts)
    
    def extract_keywords(self, text: str, max_keywords: int = 15) -> List[str]:
        """Extract keywords using configurable strategy"""
        words = text.lower().split()
        # Filter strategy: length-based filtering
        keywords = [w for w in words if len(w) > 3 and w.isalpha()]
        # Deduplication strategy
        unique_keywords = list(dict.fromkeys(keywords))  # Preserves order
        return unique_keywords[:max_keywords]
    
    def calculate_similarity(self, text1: str, text2: str) -> float:
        """Calculate text similarity using Jaccard coefficient"""
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())
        
        if not words1 or not words2:
            return 0.0
        
        intersection = words1.intersection(words2)
        union = words1.union(words2)
        
        return len(intersection) / len(union) if union else 0.0
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Observer pattern implementation for health monitoring
        Returns standardized health status
        """
        try:
            await self.initialize()
            
            # Test LLM connectivity
            test_messages = [
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Respond with 'OK' to confirm functionality."}
            ]
            
            response = await self._call_llm(test_messages, max_tokens=10)
            
            return {
                "status": "healthy",
                "agent": self.name,
                "model": self.model,
                "initialized": self._is_initialized,
                "test_response": response.strip(),
                "timestamp": datetime.utcnow().isoformat()
            }
        
        except Exception as e:
            self.logger.error(f"Health check failed for {self.name}: {str(e)}")
            return {
                "status": "unhealthy",
                "agent": self.name,
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    @abstractmethod
    async def process(self, *args, **kwargs) -> Any:
        """
        Command pattern: Main processing method
        Must be implemented by all concrete agents
        """
        pass
    
    def __str__(self) -> str:
        return f"{self.__class__.__name__}(name={self.name})"
    
    def __repr__(self) -> str:
        return self.__str__()