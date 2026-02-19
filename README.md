# TableNinja - Voice-Controlled Poker Assistant

Voice commands for online poker. Say "fold", "call", "raise to 50" etc. and the correct keystroke is sent to your poker client.

## Supported Platforms

- GGPoker
- PokerStars
- Unibet
- CoinPoker

## Setup

### 1. Install Python dependencies

```text
pip install -r requirements.txt
```

### 2. Download the Vosk speech model

Download `vosk-model-small-en-us-0.15` from:
https://alphacephei.com/vosk/models

Extract it so the folder structure looks like:

```text
tableninja_opus46/
  model/
    conf/
    graph/
    ...
  main.py
  ...
```

### 3. Configure keybindings

Edit `config.json` to set the correct keybindings for each poker platform. Placeholder values should be replaced with actual client hotkeys.

### 4. Run

```text
python main.py
```

### Live Overlay Bubble

Main mode now includes a top-center overlay bubble that:
- Shows the latest captured word or `hum`
- Keeps each event visible for 0.5 seconds
- Fades out automatically
- Replaces text immediately when a newer event arrives

### Playground Mode

Run playground mode to test microphone input, monitor Vosk recognition output, and tune hum detection settings without sending keystrokes:

```text
python main.py --playground
```

`--playground` opens a local GUI monitor by default with:
- Hum noise gauge
- Microphone level meter
- Live spectrum analyzer for low/high frequency energy balance
- Spectrum signal-state indicator (active, low signal, no signal, degraded)
- High-visibility hum trigger status indicator (triggered, cooldown, inactive, degraded)
- Hum detector controls for `enabled`, `action`, `min_duration`, `max_duration`, `cooldown`, `rms_threshold`, `rms_max`, and `debug`
- Audio preprocessing controls for `filter_lowcut`, `filter_highcut`, `filter_order`, `noise_gate_threshold_rms`, and `normalize_target_peak`
- Inline validation for invalid preprocessing ranges/orders before apply/save
- Inline validation for invalid threshold combinations before apply/save
- Live feed of captured Vosk words (bounded history)
- One-time feed rendering per captured recognition event (no refresh duplicates)
- Pause/resume controls that suppress and restore recognition-driven feed updates

If GUI startup is unavailable in the environment, playground falls back to CLI mode.

## Voice Commands

| Say this | Action |
|----------|--------|
| "fold" | Fold |
| "call" | Call |
| "check" | Check |
| "raise" | Raise |
| "raise to 50" | Set bet to 50, then raise |
| "all in" / "shove" | All in |
| "fold in advance" | Pre-fold |

## Configuration

All settings are in `config.json`:
- `platforms`: window title matching and keybindings per platform
- `voice_commands`: spoken phrases mapped to actions
- `settings`: Vosk model path and confidence threshold
- `settings.recognition`: stream chunk size, partial confirmation count, queue policy, latency debug settings

### Mapping and Target Window Workflow

1. Update `voice_commands` and `platforms.*.keybindings` in `config.json`.
2. Start the app and bring the intended poker table window to foreground once.
3. The router locks to the selected/detected table and only dispatches mapped actions there.
4. Use playground pause/resume controls to validate safe suppression behavior.

## Project Structure

Source code is organized under the `tabletalk/` package with submodules for audio, recognition, routing, config, and playground. The entrypoint remains `main.py`.

### Ultra-Fast Endpoint Tuning

This project tunes Vosk endpoint silence rules in `model/conf/model.conf` for faster finalization. If you replace the `model/` folder, re-apply those endpoint values.
