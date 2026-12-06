"""
MODULE: audio_capture
RESPONSIBILITY: Read audio from one input device, put finished utterances on a queue, report the live level.
DEPENDS ON: sounddevice, numpy, utterance_splitter
EXPOSES: SAMPLE_RATE, list_input_devices(), start_capture()
"""

import logging
import queue
from collections.abc import Callable

import numpy as np
import sounddevice

from utterance_splitter import UtteranceSplitter

SAMPLE_RATE: int = 16000
BLOCK_SECONDS: float = 0.1
MIN_UTTERANCE_SECONDS: float = 1.0

logger = logging.getLogger("samtalsstod.audio")


def list_input_devices() -> list[str]:
    devices: list = sounddevice.query_devices()
    return [device["name"] for device in devices if device["max_input_channels"] > 0]


def start_capture(
    device_name: str,
    utterance_queue: "queue.Queue[np.ndarray | str]",
    speech_rms_threshold: float,
    silence_seconds: float,
    on_level: Callable[[float, bool], None],
) -> sounddevice.InputStream:
    """Starts the stream. on_level(rms, is_collecting) is called for every 0.1 s block.
    Raises ValueError if the device does not exist. Caller must close the returned stream."""
    available_devices: list[str] = list_input_devices()
    if device_name not in available_devices:
        raise ValueError(f"Input device not found: {device_name!r}. Available: {available_devices}")

    splitter = UtteranceSplitter(
        sample_rate=SAMPLE_RATE,
        block_seconds=BLOCK_SECONDS,
        speech_rms_threshold=speech_rms_threshold,
        silence_seconds_to_end=silence_seconds,
        min_utterance_seconds=MIN_UTTERANCE_SECONDS,
    )

    def on_audio(indata: np.ndarray, frames: int, time_info: object, status: sounddevice.CallbackFlags) -> None:
        if status:
            logger.warning("audio status: %s", status)
        utterance: np.ndarray | None = splitter.add_block(indata[:, 0].copy())
        on_level(splitter.last_rms, splitter.is_collecting())
        if utterance is not None:
            utterance_queue.put(utterance)

    stream = sounddevice.InputStream(
        device=device_name,
        channels=1,
        samplerate=SAMPLE_RATE,
        blocksize=int(SAMPLE_RATE * BLOCK_SECONDS),
        dtype="float32",
        callback=on_audio,
    )
    stream.start()
    logger.info("capturing from %r", device_name)
    return stream
