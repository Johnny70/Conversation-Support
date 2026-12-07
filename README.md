# Conversation Support

Listens to the voice of an AI interviewer, transcribes the question and shows short answer hints
taken from your own profile. You answer yourself, in your own words. Everything is free: Whisper
runs locally and the hints go through your Claude subscription (`claude -p`).

## Install on Mac
1. `brew install blackhole-2ch`
2. Open *Audio MIDI Setup* → create a **Multi-Output Device** with your headphones + BlackHole 2ch
   and set it as the sound output. You hear the agent and BlackHole gets a copy.
3. `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
4. Install Claude Code and log in (`claude`) so that `claude -p` works.

## Start
```
python main.py
```
First run guides you: profile → audio source (choose *BlackHole 2ch*) → listening starts by itself.
macOS asks for microphone access for the terminal (BlackHole counts as an input) – allow it.

## Use
- **The bar** under the status line shows the audio level. The tick is where speech is detected;
  if the bar never passes the tick while the agent talks, raise *Sensitivity* in Settings.
- **Language** (top bar) tells both Whisper and Claude which language the interview is in.
  Change it any time during the call; it applies from the next question. *Auto* detects it per question.
- **Previous / Next** browse earlier questions.
- **Test question:** type a question at the bottom to try without audio.
- Window position and all settings are saved. Drag the window to your second screen once.
- The profile is re-read for every question, so edits apply immediately.

## Files
| File | Responsibility |
|---|---|
| `main.py` | entry point |
| `main_window.py` | the main window and dialogs |
| `toolbar.py`, `level_meter.py`, `answer_panel.py` | parts of the window |
| `settings_dialog.py`, `profile_dialog.py` | dialogs |
| `pipeline.py` | audio → text → hints on background threads |
| `audio_capture.py`, `utterance_splitter.py` | audio input and question detection |
| `transcribe.py`, `answer_hints.py` | Whisper and Claude |
| `settings_store.py`, `profile_store.py`, `history.py` | data |
| `theme.py` | colours and style |

## Test
```
python -m pytest
```
