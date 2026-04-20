from fastapi import APIRouter
from pydantic import BaseModel, Field
from typing import Optional
import httpx
from ..providers.lm_studio import lm_studio_provider
from ..providers.gemini import gemini_provider
from ..config import settings

router = APIRouter()

class SettingsPayload(BaseModel):
    lm_studio_url: Optional[str] = None
    lm_studio_model: Optional[str] = None
    lm_studio_timeout: Optional[int] = Field(default=None, ge=5, le=600)


class ValidationPayload(BaseModel):
    lm_studio_url: Optional[str] = None
    lm_studio_timeout: Optional[int] = Field(default=None, ge=5, le=600)


def _mask_api_key(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:4]}{'*' * (len(value) - 8)}{value[-4:]}"

@router.get("/settings")
async def get_settings():
    """Return current runtime LLM settings."""
    return {
        "lm_studio_url": lm_studio_provider.base_url,
        "lm_studio_model": lm_studio_provider.model,
        "lm_studio_timeout": lm_studio_provider.timeout,
        "gemini_model": gemini_provider.model_name if gemini_provider.client else settings.GEMINI_MODEL,
        "gemini_configured": bool(settings.GEMINI_API_KEY),
        "gemini_api_key_masked": _mask_api_key(settings.GEMINI_API_KEY),
    }

@router.post("/settings/update")
async def update_settings(payload: SettingsPayload):
    """Update runtime LM Studio settings without restarting the server."""
    if payload.lm_studio_url is not None:
        lm_studio_provider.base_url = payload.lm_studio_url.rstrip("/")
    if payload.lm_studio_model is not None:
        lm_studio_provider.model = payload.lm_studio_model
    if payload.lm_studio_timeout is not None:
        lm_studio_provider.timeout = payload.lm_studio_timeout

    return {
        "ok": True,
        "lm_studio_url": lm_studio_provider.base_url,
        "lm_studio_model": lm_studio_provider.model,
        "lm_studio_timeout": lm_studio_provider.timeout,
        "gemini_model": gemini_provider.model_name if gemini_provider.client else settings.GEMINI_MODEL,
        "gemini_configured": bool(settings.GEMINI_API_KEY),
        "gemini_api_key_masked": _mask_api_key(settings.GEMINI_API_KEY),
    }


@router.post("/settings/validate")
async def validate_settings(payload: ValidationPayload):
    """Validate LM Studio connectivity with current or provided settings."""
    lm_url = (payload.lm_studio_url or lm_studio_provider.base_url).rstrip("/")
    lm_timeout = payload.lm_studio_timeout or lm_studio_provider.timeout

    lm_ok = False
    lm_error = None
    try:
        async with httpx.AsyncClient(timeout=lm_timeout) as client:
            resp = await client.get(f"{lm_url}/models")
            resp.raise_for_status()
            lm_ok = True
    except Exception as exc:
        lm_error = str(exc)

    return {
        "lm_studio": {"ok": lm_ok, "error": lm_error},
    }
