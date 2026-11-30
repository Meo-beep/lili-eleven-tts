
import os
import logging

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field
import httpx

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("lili-eleven-tts")

app = FastAPI(title="Lili ElevenLabs TTS", version="1.0.0")

ELEVEN_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
DEFAULT_VOICE_ID = os.getenv("ELEVEN_VOICE_ID", "")
DEFAULT_MODEL_ID = os.getenv(
    "ELEVEN_MODEL_ID",
    "eleven_multilingual_v2"
)


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=5000)
    voice: str | None = None


@app.get("/")
def root():
    return {
        "service": "Lili ElevenLabs TTS",
        "status": "ok"
    }


@app.get("/health")
def health():
    return {
        "status": "ok",
        "configured": bool(
            ELEVEN_API_KEY and DEFAULT_VOICE_ID
        )
    }


@app.post("/tts")
async def tts(payload: TTSRequest):

    if not ELEVEN_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="ElevenLabs API key is not configured"
        )

    voice_id = (
        payload.voice or DEFAULT_VOICE_ID
    ).strip()

    if not voice_id:
        raise HTTPException(
            status_code=503,
            detail="ElevenLabs voice ID is not configured"
        )

    url = (
        "https://api.elevenlabs.io/v1/"
        f"text-to-speech/{voice_id}"
    )

    params = {
        "output_format": "pcm_16000"
    }

    body = {
        "text": payload.text,
        "model_id": DEFAULT_MODEL_ID
    }

    headers = {
        "xi-api-key": ELEVEN_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/octet-stream"
    }

    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(
                60.0,
                connect=15.0
            )
        ) as client:

            response = await client.post(
                url,
                params=params,
                headers=headers,
                json=body
            )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="ElevenLabs request timed out"
        )

    except httpx.RequestError as exc:
        logger.warning(
            "Upstream request error: %s",
            exc.__class__.__name__
        )

        raise HTTPException(
            status_code=502,
            detail="Unable to reach ElevenLabs"
        )

    if response.status_code != 200:

        logger.warning(
            "ElevenLabs returned HTTP %s",
            response.status_code
        )

        if response.status_code == 429:
            raise HTTPException(
                status_code=429,
                detail="TTS provider rate limit or quota reached"
            )

        raise HTTPException(
            status_code=502,
            detail=(
                "ElevenLabs TTS failed "
                f"(HTTP {response.status_code})"
            )
        )

    return Response(
        content=response.content,
        media_type="application/octet-stream"
    )
