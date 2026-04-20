import logging
from typing import Optional, AsyncGenerator, Union, List
from google import genai
from google.genai import types
from .base import LLMProvider
from ..config import settings

logger = logging.getLogger(__name__)

class GeminiProvider(LLMProvider):
    def __init__(self):
        self.client = None
        if settings.GEMINI_API_KEY:
            self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
            self.model_name = settings.GEMINI_MODEL
        else:
            logger.warning("Gemini API key not found in settings.")

    async def generate(
        self, 
        system_prompt: str, 
        user_prompt: str, 
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        json_mode: bool = False,
        session_id: Optional[str] = None
    ) -> str:
        if not self.client:
            raise ValueError("Gemini client not initialized. Check API key.")

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            max_output_tokens=max_tokens or settings.GEMINI_MAX_TOKENS,
            temperature=temperature or settings.GEMINI_TEMPERATURE,
            response_mime_type="application/json" if json_mode else "text/plain"
        )

        try:
            response = await self.client.aio.models.generate_content(
                model=self.model_name,
                contents=user_prompt,
                config=config
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini generation failed: {e}")
            raise

    async def generate_stream(
        self, 
        system_prompt: str, 
        user_prompt: str, 
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        session_id: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        if not self.client:
            raise ValueError("Gemini client not initialized. Check API key.")

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            max_output_tokens=max_tokens or settings.GEMINI_MAX_TOKENS,
            temperature=temperature or settings.GEMINI_TEMPERATURE
        )

        try:
            response = await self.client.aio.models.generate_content_stream(
                model=self.model_name,
                contents=user_prompt,
                config=config
            )
            async for chunk in response:
                if chunk.text:
                    yield chunk.text
        except Exception as e:
            logger.error(f"Gemini streaming failed: {e}")
            raise

    async def analyze_image(
        self, 
        image_bytes: bytes, 
        media_type: str, 
        prompt: str, 
        system_prompt: Optional[str] = None
    ) -> str:
        if not self.client:
            raise ValueError("Gemini client not initialized. Check API key.")

        config = types.GenerateContentConfig(
            system_instruction=system_prompt
        )
        
        # In the new SDK, images can be passed as types.Part
        contents = [
            types.Part.from_bytes(data=image_bytes, mime_type=media_type),
            prompt
        ]
        
        try:
            response = await self.client.aio.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=config
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini vision analysis failed: {e}")
            raise

gemini_provider = GeminiProvider()
