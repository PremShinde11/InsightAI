from abc import ABC, abstractmethod
from typing import Optional, Any, Dict, List

class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
    async def generate(
        self, 
        system_prompt: str, 
        user_prompt: str, 
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        json_mode: bool = False,
        session_id: Optional[str] = None
    ) -> str:
        """Generate a response from the LLM."""
        pass

    @abstractmethod
    async def generate_stream(
        self, 
        system_prompt: str, 
        user_prompt: str, 
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        session_id: Optional[str] = None
    ):
        """Generate a streaming response from the LLM."""
        pass

    @abstractmethod
    async def analyze_image(
        self, 
        image_bytes: bytes, 
        media_type: str, 
        prompt: str,
        system_prompt: Optional[str] = None
    ) -> str:
        """Analyze an image using the LLM."""
        pass
