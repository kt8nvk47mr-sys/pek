"""TTS synthesis and voice listing."""
from __future__ import annotations

import os

from .exceptions import NotFoundError


class TtsMixin:
    """TTS synthesis and voice listing."""

    def synthesize(self, text: str, voice: str = "male") -> str:
        from ...integrations.tts_service import text_to_speech
        return text_to_speech(text, voice)

    def list_voices(self) -> list[dict]:
        from ...integrations.tts_service import get_available_voices
        return get_available_voices()

    @staticmethod
    def serve_audio(path: str):
        from fastapi.responses import FileResponse
        if not os.path.isfile(path):
            raise NotFoundError("Audio not found")
        return FileResponse(path, media_type="audio/mpeg")
