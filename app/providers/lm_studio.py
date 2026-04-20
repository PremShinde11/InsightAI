import httpx
import json
import logging
from typing import Optional, AsyncGenerator
from .base import LLMProvider
from ..config import settings
from .connection_manager import get_connection_manager

logger = logging.getLogger(__name__)
connection_manager = get_connection_manager()

class LMStudioProvider(LLMProvider):
    def __init__(self):
        self.base_url = settings.LM_STUDIO_BASE_URL
        self.model = settings.LM_STUDIO_MODEL
        self.timeout = settings.LM_STUDIO_TIMEOUT

    async def generate(
        self, 
        system_prompt: str, 
        user_prompt: str, 
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        json_mode: bool = False,
        session_id: Optional[str] = None
    ) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "max_tokens": max_tokens or settings.LM_STUDIO_MAX_TOKENS,
            "temperature": temperature or settings.LM_STUDIO_TEMPERATURE,
        }
        
        # Many local models crash with 400 if response_format JSON is enforced.
        # We rely on the system prompt to enforce JSON output.
        # if json_mode:
        #     payload["response_format"] = {"type": "json_object"}

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                # Make the request and register it for tracking
                response = await client.post(f"{self.base_url}/chat/completions", json=payload)
                
                # Register request for kill-switch if session_id provided
                if session_id:
                    connection_manager.register(session_id, response.request, client)
                
                try:
                    response.raise_for_status()
                    data = response.json()
                    return data["choices"][0]["message"]["content"]
                finally:
                    # Unregister after completion (success or error)
                    if session_id:
                        connection_manager.unregister(session_id)
            except Exception as e:
                if session_id:
                    connection_manager.unregister(session_id)
                logger.error(f"LM Studio generation failed: {e}")
                raise

    async def generate_stream(
        self, 
        system_prompt: str, 
        user_prompt: str, 
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        session_id: Optional[str] = None
    ) -> AsyncGenerator[str, None]:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "max_tokens": max_tokens or settings.LM_STUDIO_MAX_TOKENS,
            "temperature": temperature or settings.LM_STUDIO_TEMPERATURE,
            "stream": True
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                async with client.stream("POST", f"{self.base_url}/chat/completions", json=payload) as response:
                    # Register stream request for kill-switch
                    if session_id:
                        connection_manager.register(session_id, response.request, client)
                    
                    try:
                        async for line in response.aiter_lines():
                            if not line or line == "data: [DONE]":
                                continue
                            if line.startswith("data: "):
                                try:
                                    chunk = json.loads(line[6:])
                                    delta = chunk["choices"][0].get("delta", {})
                                    if "content" in delta:
                                        yield delta["content"]
                                except json.JSONDecodeError:
                                    continue
                    finally:
                        # Unregister after stream completes
                        if session_id:
                            connection_manager.unregister(session_id)
            except Exception as e:
                if session_id:
                    connection_manager.unregister(session_id)
                logger.error(f"LM Studio streaming failed: {e}")
                raise

    async def analyze_image(self, image_bytes, media_type, prompt, system_prompt=None) -> str:
        # LM Studio standard endpoints don't always support Vision the same way as Gemini
        # but we can implement it if the model supports it. For now, Gemma-4 isn't vision-primary.
        # Fallback to local vision model or just not supported.
        raise NotImplementedError("Vision not yet implemented for LM Studio provider.")

lm_studio_provider = LMStudioProvider()
