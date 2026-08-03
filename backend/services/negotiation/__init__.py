"""Negotiation module — digital twin for negotiation training.

Modules:
  - catalog: OpponentCatalog, NegotiationCatalog (CRUD, comparison)
  - analytics: OpponentAnalytics (NLP profiles, strategy, recommendations)
  - training: TrainingEngine (simulation sessions, history, stats)
  - audio: AudioPipeline (upload, transcribe, list)
  - tts: TtsMixin (TTS synthesis, voices)
  - exceptions: NotFoundError, ValidationError
"""
from .exceptions import NotFoundError, ValidationError
from .catalog import OpponentCatalog, NegotiationCatalog
from .analytics import OpponentAnalytics
from .training import TrainingEngine
from .audio import AudioPipeline
from .tts import TtsMixin
from .knowledge import KnowledgeBase


class NegotiationService(
    OpponentCatalog,
    NegotiationCatalog,
    AudioPipeline,
    OpponentAnalytics,
    TrainingEngine,
    TtsMixin,
    KnowledgeBase,
):
    """Unified facade — delegates to focused modules.

    Inherits all methods from the 7 components above.
    Kept for backward compatibility with existing code and tests.
    """
    pass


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
    "KnowledgeBase",
]
