"""
LLM Configuration for the CrewAI Framework
This file explicitly defines the Gemini model to be used by all agents,
ensuring the system does not default to OpenAI.
"""

import os
from config.settings import settings

# Define the LLM configuration as a dictionary
gemini_llm_config = {
    "model": "google/gemini-1.5-flash",  # LiteLLM's preferred provider/model format
    "api_key": settings.GEMINI_API_KEY,
    "provider": "google-generative-ai"
}

# Set environment variables for compatibility
os.environ["GOOGLE_API_KEY"] = settings.GEMINI_API_KEY
os.environ["EMBEDDINGS_GOOGLE_API_KEY"] = settings.GEMINI_API_KEY

# Explicitly set the embedder for memory and knowledge sources
embedder_config = {
    "provider": "google-generativeai",
    "config": {
        "model": "models/embedding-001"
    }
}
