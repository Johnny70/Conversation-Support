# Samtalsstöd

Lyssnar på agentens röst, skriver ut frågan och visar korta stödpunkter ur din egen profil.
Du svarar själv, med egna ord. Allt är gratis: Whisper körs lokalt och stödpunkterna går via
din Claude-prenumeration (`claude -p`).

## Installera på Mac
1. `brew install blackhole-2ch`
2. Öppna *Audio MIDI Setup* → skapa **Multi-Output Device** med dina hörlurar + BlackHole 2ch,
   och sätt det som ljudutgång. Då hör du agenten och BlackHole får en kopia.
3. `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
4. Installera Claude Code och logga in (`claude`), så att `claude -p` fungerar.

## Starta
```
python main.py
```
Första gången guidas du: profil → ljudkälla (välj *BlackHole 2ch*) → lyssning startar själv.
Mac frågar om mikrofonåtkomst för terminalen (BlackHole räknas som ingång) – tillåt.

## Använda
- **Stapeln** under statusraden visar ljudnivån. Strecket är gränsen där tal registreras;
  ligger stapeln aldrig över strecket när agenten pratar: höj *Känslighet* i Inställningar.
- **Föregående / Nästa** bläddrar bland tidigare frågor.
- **Testfråga:** skriv en fråga längst ned för att prova utan ljud.
- Fönstrets plats och alla inställningar sparas. Dra fönstret till sekundärskärmen en gång.
- Profilen läses om vid varje fråga, så ändringar gäller direkt.

## Filer
| Fil | Ansvar |
|---|---|
| `main.py` | startpunkt |
| `main_window.py` | huvudfönstret och dialogerna |
| `toolbar.py`, `level_meter.py`, `answer_panel.py` | delar av fönstret |
| `settings_dialog.py`, `profile_dialog.py` | dialoger |
| `pipeline.py` | ljud → text → stödpunkter på bakgrundstrådar |
| `audio_capture.py`, `utterance_splitter.py` | ljudinläsning och frågeavgränsning |
| `transcribe.py`, `answer_hints.py` | Whisper och Claude |
| `settings_store.py`, `profile_store.py`, `history.py` | data |
| `theme.py` | färger och stil |

## Test
```
python -m pytest
```
