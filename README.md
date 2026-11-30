# Lili ElevenLabs TTS backend

Small FastAPI proxy for Lili. Keeps the `/tts` endpoint and returns raw PCM 16 kHz audio.

## Files
- `main.py` — FastAPI `/tts` endpoint and health endpoints
- `requirements.txt` — Python dependencies

## Environment variables (Render)
- `ELEVENLABS_API_KEY` — secret API key (do not commit it)
- `ELEVEN_VOICE_ID` — selected ElevenLabs voice ID
- `ELEVEN_MODEL_ID` — optional; defaults to `eleven_multilingual_v2`

## Endpoint
`POST /tts` with JSON body:
```json
{"text":"Xin chào, mình là Lili."}
```
Optional `voice` field can override the server default voice ID:
```json
{"text":"Xin chào!","voice":"VOICE_ID"}
```
Returns raw PCM 16 kHz audio (`application/octet-stream`).

## Run locally
```bash
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

**Note:** Calling ElevenLabs API may consume credits and could incur costs depending on account terms. Do not add billing or enable paid usage without a parent/guardian's help.
