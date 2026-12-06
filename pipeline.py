"""
MODULE: pipeline
RESPONSIBILITY: Run capture -> transcription -> hints on background threads and report to the UI via an event queue.
DEPENDS ON: audio_capture, transcribe, answer_hints, settings_store, faster_whisper, sounddevice
EXPOSES: Pipeline

EVENTS put on the queue (kind, payload):
  ("status", "stopped" | "loading" | "listening" | "transcribing" | "thinking")
  ("level", (rms: float, is_collecting: bool))
  ("question", question_text: str)
  ("hints", hint_text: str)
  ("error", message: str)   # start failed; pipeline is stopped
"""

import logging
import queue
import threading
from collections.abc import Callable

import numpy as np
import sounddevice
from faster_whisper import WhisperModel

import audio_capture
from answer_hints import build_system_prompt, make_hints
from settings_store import SENSITIVITY_THRESHOLDS, Settings
from transcribe import load_model, transcribe_utterance

logger = logging.getLogger("samtalsstod.pipeline")

EMPTY_PROFILE_MESSAGE: str = "Din profil är tom. Öppna Inställningar → Redigera profil och skriv in dina uppgifter."


def describe_start_error(error: Exception) -> str:
    if isinstance(error, ValueError):
        return "Ljudkällan hittades inte. Välj en annan under Inställningar."
    if isinstance(error, sounddevice.PortAudioError):
        return "Kunde inte öppna ljudkällan. Kontrollera att mikrofonåtkomst är tillåten för programmet."
    return f"Kunde inte starta: {error}"


class Pipeline:
    def __init__(self, events: "queue.Queue[tuple[str, object]]", profile_provider: Callable[[], str]) -> None:
        self.events = events
        self.profile_provider = profile_provider
        self.work_queue: "queue.Queue[np.ndarray | str]" = queue.Queue()
        self.stream: sounddevice.InputStream | None = None
        self.whisper_model: WhisperModel | None = None
        self.loaded_model_size: str = ""
        threading.Thread(target=self._worker_loop, daemon=True).start()

    def start(self, settings: Settings) -> None:
        """Returns at once; progress and errors arrive as events."""
        threading.Thread(target=self._start_blocking, args=(settings,), daemon=True).start()

    def stop(self) -> None:
        self._close_stream()
        self.events.put(("status", "stopped"))

    def ask(self, question_text: str) -> None:
        """Answers a typed question (no audio needed)."""
        self.work_queue.put(question_text)

    def _close_stream(self) -> None:
        stream = self.stream
        self.stream = None
        if stream is not None:
            stream.stop()
            stream.close()

    def _start_blocking(self, settings: Settings) -> None:
        self._close_stream()
        self.events.put(("status", "loading"))
        try:
            if self.whisper_model is None or self.loaded_model_size != settings.whisper_model:
                self.whisper_model = load_model(settings.whisper_model)
                self.loaded_model_size = settings.whisper_model
            self.stream = audio_capture.start_capture(
                settings.device_name,
                self.work_queue,
                SENSITIVITY_THRESHOLDS[settings.sensitivity],
                settings.silence_seconds,
                self._report_level,
            )
        except Exception as error:
            logger.exception("could not start listening")
            self.events.put(("error", describe_start_error(error)))
            return
        self.events.put(("status", "listening"))

    def _report_level(self, rms: float, is_collecting: bool) -> None:
        self.events.put(("level", (rms, is_collecting)))

    def _worker_loop(self) -> None:
        while True:
            item = self.work_queue.get()
            if isinstance(item, str):
                self._answer_question(item)
            else:
                self._handle_utterance(item)

    def _handle_utterance(self, utterance: np.ndarray) -> None:
        self.events.put(("status", "transcribing"))
        question_text: str = transcribe_utterance(self.whisper_model, utterance)
        if not question_text:
            self._report_idle()
            return
        self._answer_question(question_text)

    def _answer_question(self, question_text: str) -> None:
        self.events.put(("question", question_text))
        self.events.put(("status", "thinking"))
        try:
            system_prompt: str = build_system_prompt(self.profile_provider())
        except ValueError:
            logger.warning("profile is empty")
            self.events.put(("hints", EMPTY_PROFILE_MESSAGE))
            self._report_idle()
            return
        self.events.put(("hints", make_hints(system_prompt, question_text)))
        self._report_idle()

    def _report_idle(self) -> None:
        self.events.put(("status", "listening" if self.stream is not None else "stopped"))
