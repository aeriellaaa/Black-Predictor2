import os
from datetime import datetime


def tts_synthesize(body):
    text = body.get("text", "")
    voice = body.get("voice", "female-indian")
    provider = body.get("provider", "mock")
    # Hook point for real TTS providers.
    return {
        "provider": provider,
        "voice": voice,
        "audio_url": f"/static/mock-audio/{voice}.mp3",
        "text": text,
        "generated_at": datetime.utcnow().isoformat() + "Z",
    }


def stt_transcribe(body):
    provider = body.get("provider", "mock")
    fallback_text = body.get("mock_text", "Rain forecast check for tonight")
    # Hook point for real STT providers.
    return {
        "provider": provider,
        "transcript": fallback_text,
        "confidence": 0.91,
        "generated_at": datetime.utcnow().isoformat() + "Z",
    }


def whatsapp_webhook(payload):
    has_token = bool(os.getenv("WHATSAPP_API_TOKEN"))
    return {
        "status": "received",
        "provider_ready": has_token,
        "message_preview": payload.get("message", "")[:120],
    }


def alexa_webhook(payload):
    intent = payload.get("intent", "UnknownIntent")
    response_text = (
        "Outage Oracle online. I can check battery survival and set inverter to critical loads."
    )
    return {
        "intent": intent,
        "response_text": response_text,
        "session_end": False,
    }
