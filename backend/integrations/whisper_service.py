"""Speech-to-text via OpenAI Whisper API."""
from ..services.openai_client import get_client


def transcribe_audio(file_path: str, language: str = "ru") -> dict:
    """Transcribe audio file using Whisper API."""
    client = get_client()
    with open(file_path, "rb") as audio_file:
        result = client.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file,
            language=language,
            response_format="verbose_json",
        )
    return {
        "text": result.text,
        "language": result.language,
        "duration": result.duration,
        "segments": [
            {"start": s.start, "end": s.end, "text": s.text}
            for s in result.segments
        ] if hasattr(result, "segments") else [],
    }
