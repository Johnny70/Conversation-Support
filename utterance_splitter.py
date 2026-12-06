"""
MODULE: utterance_splitter
RESPONSIBILITY: Turn a stream of audio blocks into complete utterances (speech followed by silence).
DEPENDS ON: numpy
EXPOSES: UtteranceSplitter
"""

import numpy as np


class UtteranceSplitter:
    """Collects blocks while someone speaks; returns the full utterance once silence lasts long enough.

    Input blocks: float32 mono numpy arrays, all the same length.
    """

    def __init__(
        self,
        sample_rate: int,
        block_seconds: float,
        speech_rms_threshold: float,
        silence_seconds_to_end: float,
        min_utterance_seconds: float,
    ) -> None:
        self.sample_rate: int = sample_rate
        self.block_seconds: float = block_seconds
        self.speech_rms_threshold: float = speech_rms_threshold
        self.blocks_of_silence_to_end: int = round(silence_seconds_to_end / block_seconds)
        self.min_blocks_in_utterance: int = round(min_utterance_seconds / block_seconds)
        self.current_blocks: list[np.ndarray] = []
        self.silent_blocks_in_a_row: int = 0
        self.last_rms: float = 0.0

    def is_collecting(self) -> bool:
        """True while a possible utterance is being recorded."""
        return len(self.current_blocks) > 0

    def add_block(self, block: np.ndarray) -> np.ndarray | None:
        """Returns the finished utterance as one array, or None if the speaker is not done yet."""
        self.last_rms = float(np.sqrt(np.mean(np.square(block))))
        block_is_speech: bool = self.last_rms >= self.speech_rms_threshold

        if not self.current_blocks and not block_is_speech:
            return None

        self.current_blocks.append(block)
        if block_is_speech:
            self.silent_blocks_in_a_row = 0
            return None

        self.silent_blocks_in_a_row += 1
        if self.silent_blocks_in_a_row < self.blocks_of_silence_to_end:
            return None

        finished_blocks: list[np.ndarray] = self.current_blocks
        self.current_blocks = []
        self.silent_blocks_in_a_row = 0
        speech_block_count: int = len(finished_blocks) - self.blocks_of_silence_to_end
        if speech_block_count < self.min_blocks_in_utterance:
            return None
        return np.concatenate(finished_blocks)
