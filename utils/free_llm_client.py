"""
Free LLM Client - Supports Google Gemini as primary LLM provider
Focuses on Google Gemini with HuggingFace as fallback
"""


from typing import Dict, List, Any, Optional, Union
import asyncio
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from dotenv import load_dotenv
load_dotenv()

from utils.logger import get_logger



class LLMProvider(Enum):
    """Available LLM providers"""
    GEMINI = "gemini"


@dataclass
class LLMConfig:
    """LLM provider configuration"""
    provider: LLMProvider
    model_name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    max_tokens: int = 2000
    temperature: float = 0.7


class BaseLLMClient(ABC):
    """Abstract base class for LLM clients"""
    
    def __init__(self, config: LLMConfig):
        self.config = config
        self.logger = get_logger(f"llm.{config.provider.value}")
    
    @abstractmethod
    async def generate_text(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate text from messages"""
        pass
    
    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        """Check if the LLM service is available"""
        pass


class GeminiClient(BaseLLMClient):
    """Google Gemini API client"""
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self._client = None
    
    def _get_client(self):
        """Get or create Gemini client"""
        if self._client is None:
            try:
                import google.generativeai as genai
                
                api_key = self.config.api_key or os.getenv('GEMINI_API_KEY') or os.getenv('GOOGLE_API_KEY')
                if not api_key:
                    raise ValueError("Gemini API key not found. Set GEMINI_API_KEY or GOOGLE_API_KEY environment variable.")
                
                genai.configure(api_key=api_key)
                self._client = genai.GenerativeModel(self.config.model_name or 'gemini-1.5-flash')
                
            except ImportError:
                raise ImportError("google-generativeai not installed. Run: pip install google-generativeai")
        
        return self._client
    
    async def generate_text(
        self,
        messages: List[Dict[str, str]], 
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate text using Gemini"""
        try:
            client = self._get_client()
            
            # Convert messages to Gemini format
            prompt = self._convert_messages_to_prompt(messages)
            
            # Configure generation
            generation_config = {
                'temperature': temperature or self.config.temperature,
                'max_output_tokens': max_tokens or self.config.max_tokens,
            }
            
            # Generate response
            response = await asyncio.to_thread(
                client.generate_content,
                prompt,
                generation_config=generation_config
            )
            
            return response.text
        
        except Exception as e:
            self.logger.error(f"Gemini generation failed: {str(e)}")
            raise
    
    def _convert_messages_to_prompt(self, messages: List[Dict[str, str]]) -> str:
        """Convert OpenAI-style messages to Gemini prompt"""
        prompt_parts = []
        
        for message in messages:
            role = message.get('role', 'user')
            content = message.get('content', '')
            
            if role == 'system':
                prompt_parts.append(f"Instructions: {content}")
            elif role == 'user':
                prompt_parts.append(f"Human: {content}")
            elif role == 'assistant':
                prompt_parts.append(f"Assistant: {content}")
        
        return "\n\n".join(prompt_parts)
    
    async def health_check(self) -> Dict[str, Any]:
        """Check Gemini service health"""
        try:
            client = self._get_client()
            
            # Test with a simple prompt
            response = await asyncio.to_thread(
                client.generate_content,
                "Say 'OK' if you can respond.",
                generation_config={'max_output_tokens': 10}
            )
            
            return {
                'status': 'healthy',
                'provider': 'gemini',
                'model': self.config.model_name,
                'test_response': response.text.strip()
            }
        
        except Exception as e:
            return {
                'status': 'unhealthy', 
                'provider': 'gemini',
                'error': str(e)
            }






class FreeLLMManager:
    """Manages only Gemini LLM provider (no fallback)"""
    def __init__(self):
        self.logger = get_logger("free_llm_manager")
        self.config = LLMConfig(
            provider=LLMProvider.GEMINI,
            model_name="gemini-2.5-flash",
            max_tokens=2000
        )
        self.client = GeminiClient(self.config)

    async def generate_text(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> str:
        """Generate text using Gemini only"""
        try:
            self.logger.info("Using Gemini for text generation")
            return await self.client.generate_text(
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )
        except Exception as e:
            self.logger.error(f"Gemini failed: {str(e)}")
            raise

    async def health_check(self) -> Dict[str, Any]:
        """Check health of Gemini provider"""
        return await self.client.health_check()

    def get_available_providers(self) -> List[str]:
        return [LLMProvider.GEMINI.value]

# Global instance
free_llm_manager = FreeLLMManager()