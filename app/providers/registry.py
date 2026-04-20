from enum import Enum
from .base import LLMProvider
from .lm_studio import lm_studio_provider
from .gemini import gemini_provider

class ProviderType(str, Enum):
    LOCAL = "local"
    GEMINI = "gemini"

def get_provider(provider_type: ProviderType = ProviderType.LOCAL) -> LLMProvider:
    """Factory function to get the requested LLM provider."""
    if provider_type == ProviderType.GEMINI:
        return gemini_provider
    return lm_studio_provider
