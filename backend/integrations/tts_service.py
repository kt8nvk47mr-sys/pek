"""Text-to-Speech service using edge-tts (free, on-premise)."""
import asyncio
import tempfile
import os
from pathlib import Path

# Voice mapping for Russian
VOICES = {
    "male": "ru-RU-DmitryNeural",
    "female": "ru-RU-SvetlanaNeural",
}


async def text_to_speech_async(text: str, voice: str = "male", output_path: str | None = None) -> str:
    """Convert text to speech using edge-tts."""
    import edge_tts

    voice_id = VOICES.get(voice, VOICES["male"])

    if output_path is None:
        output_path = tempfile.mktemp(suffix=".mp3")

    communicate = edge_tts.Communicate(text, voice_id)
    await communicate.save(output_path)

    return output_path


def text_to_speech(text: str, voice: str = "male", output_path: str | None = None) -> str:
    """Synchronous wrapper for text_to_speech_async."""
    return asyncio.run(text_to_speech_async(text, voice, output_path))


def get_available_voices() -> list[dict]:
    """List available Russian voices."""
    return [
        {"id": "male", "name": "Дмитрий (мужской)", "voice_id": VOICES["male"]},
        {"id": "female", "name": "Светлана (женский)", "voice_id": VOICES["female"]},
    ]
