# tabletalk Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-02-19

## Active Technologies
- JSON config file (`C:\Users\clydez\source\repos\tabletalk\config.json`) (001-voice-keystroke-mapping)
- Python 3.x + `vosk`, `sounddevice`, `numpy`, `scipy` (001-voice-keystroke-mapping)
- JSON file at `C:\Users\clydez\source\repos\tabletalk\config.json` + in-memory runtime state (001-voice-keystroke-mapping)
- Python 3.x + `vosk`, `sounddevice`, `numpy`, `scipy`, Python standard GUI toolkit (Tkinter) (001-playground-audio-gui)
- In-memory session state only for live UI diagnostics; existing `C:\Users\clydez\source\repos\tabletalk\config.json` remains unchanged (001-playground-audio-gui)
- Python 3.x + `vosk`, `sounddevice`, `numpy`, `scipy`, Tkinter (001-fix-feed-pause)
- In-memory session/feed state during runtime; existing `C:\Users\clydez\source\repos\tabletalk\config.json` remains unchanged (001-fix-feed-pause)
- Python 3.x + vosk, sounddevice, numpy, scipy, Tkinter (stdlib) (001-humming-indicator-controls)
- JSON configuration file at `C:\Users\clydez\source\repos\tabletalk\config.json` plus in-memory runtime state (001-humming-indicator-controls)
- In-memory runtime state only; existing `C:\Users\clydez\source\repos\tabletalk\config.json` remains unchanged (001-word-hum-overlay)

- Python 3.x + vosk, sounddevice, numpy, scipy (001-voice-keystroke-mapping)

## Project Structure

```text
src/
tests/
```

## Commands

cd src; pytest; ruff check .

## Code Style

Python 3.x: Follow standard conventions

## Recent Changes
- 001-word-hum-overlay: Added Python 3.x + vosk, sounddevice, numpy, scipy, Tkinter (stdlib)
- 001-audio-spectrum-config: Added Python 3.x + vosk, sounddevice, numpy, scipy, Tkinter (stdlib)
- 001-humming-indicator-controls: Added Python 3.x + vosk, sounddevice, numpy, scipy, Tkinter (stdlib)


<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->
