import numpy as np

from utterance_splitter import UtteranceSplitter

BLOCK = 1600
LOUD = np.full(BLOCK, 0.2, dtype=np.float32)
QUIET = np.zeros(BLOCK, dtype=np.float32)


def make_splitter() -> UtteranceSplitter:
    return UtteranceSplitter(16000, 0.1, 0.01, 1.0, 0.5)


def feed(splitter: UtteranceSplitter, blocks: list[np.ndarray]) -> list[np.ndarray]:
    results = [splitter.add_block(b) for b in blocks]
    return [r for r in results if r is not None]


def test_speech_then_silence_returns_one_utterance() -> None:
    utterances = feed(make_splitter(), [LOUD] * 10 + [QUIET] * 10)
    assert len(utterances) == 1
    assert len(utterances[0]) == 20 * BLOCK


def test_silence_only_returns_nothing() -> None:
    assert feed(make_splitter(), [QUIET] * 30) == []


def test_short_noise_is_dropped() -> None:
    assert feed(make_splitter(), [LOUD] * 2 + [QUIET] * 10) == []


def test_level_and_collecting_state_are_reported() -> None:
    splitter = make_splitter()
    assert not splitter.is_collecting()
    splitter.add_block(LOUD)
    assert splitter.is_collecting()
    assert abs(splitter.last_rms - 0.2) < 1e-6


def test_silence_of_1_2_seconds_is_exactly_12_blocks() -> None:
    splitter = UtteranceSplitter(16000, 0.1, 0.01, 1.2, 0.5)
    assert splitter.blocks_of_silence_to_end == 12


def test_short_pause_inside_speech_does_not_split() -> None:
    utterances = feed(make_splitter(), [LOUD] * 5 + [QUIET] * 3 + [LOUD] * 5 + [QUIET] * 10)
    assert len(utterances) == 1
