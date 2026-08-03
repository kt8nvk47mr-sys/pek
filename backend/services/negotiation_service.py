"""NegotiationService — facade for backward compatibility.

Actual implementation lives in backend/services/negotiation/ package:
  - catalog.py: OpponentCatalog, NegotiationCatalog
  - analytics.py: OpponentAnalytics
  - training.py: TrainingEngine
  - audio.py: AudioPipeline
  - tts.py: TtsMixin
"""
from .negotiation import (
    NegotiationService,
    NotFoundError,
    ValidationError,
    OpponentCatalog,
    NegotiationCatalog,
    OpponentAnalytics,
    TrainingEngine,
    AudioPipeline,
    TtsMixin,
)

__all__ = [
    "NegotiationService",
    "NotFoundError",
    "ValidationError",
    "OpponentCatalog",
    "NegotiationCatalog",
    "OpponentAnalytics",
    "TrainingEngine",
    "AudioPipeline",
    "TtsMixin",
]
