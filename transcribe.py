"""
MODULE: transcribe
RESPONSIBILITY: Convert one utterance (float32 mono, 16 kHz) to text with a local Whisper model. Free, offline.
DEPENDS ON: faster_whisper, numpy
EXPOSES: load_model(), transcribe_utterance()
"""

import logging

import numpy as np
from faster_whisper import WhisperModel

logger = logging.getLogger("samtalsstod.transcribe")

def load_model(model_size: str) -> WhisperModel:
    """model_size: tiny, base or small. Downloads the model on first use, then loads it from disk."""
    return WhisperModel(model_size, device="cpu", compute_type="int8")


def transcribe_utterance(model: WhisperModel, samples: np.ndarray, language_code: str | None) -> str:
    """language_code: e.g. "en", or None to let Whisper detect it.
    Returns the text, or an empty string if transcription failed (failure is logged)."""
    try:
        segments, _info = model.transcribe(samples, language=language_code, beam_size=1, vad_filter=True)
        return " ".join(segment.text.strip() for segment in segments).strip()
    except Exception:
        logger.exception("transcription failed")
        return ""
