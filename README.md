# TableNinja - Voice-Controlled Poker Assistant

Voice commands for online poker. Say "fold", "call", "raise to 50" etc. and the correct keystroke is sent to your poker client.

## Supported Platforms

- GGPoker
- PokerStars
- Unibet
- CoinPoker

## Setup

### 1. Install Python dependencies

```
pip install -r requirements.txt
```

### 2. Download the Vosk speech model

Download **vosk-model-small-en-us-0.15** from:
https://alphacephei.com/vosk/models

Extract it so the folder structure looks like:
```
tableninja_opus46/
  model/
    conf/
    graph/
    ...
  main.py
  ...
```

### 3. Configure keybindings

Edit `config.json` to set the correct keybindings for each poker platform. The placeholder values need to be replaced with the actual hotkeys your poker clients use.

### 4. Run

```
python main.py
```

## Voice Commands

| Say this          | Action           |
|-------------------|------------------|
| "fold"            | Fold             |
| "call"            | Call             |
| "check"           | Check            |
| "raise"           | Raise            |
| "raise to 50"     | Set bet to 50, then raise |
| "all in" / "shove"| All in           |
| "fold in advance" | Pre-fold         |

## Configuration

All settings are in `config.json`:
- **platforms**: window title matching + keybindings per platform
- **voice_commands**: which spoken phrases map to which actions
- **settings**: Vosk model path and confidence threshold
- **settings.recognition**: low-latency stream chunk size, partial confirmation count, queue policy, and latency debug output
  - Accuracy controls: `partial_min_chars`, `partial_exact_phrase`, and `confidence_threshold`

### Ultra-Fast Endpoint Tuning

This project also tunes Vosk endpoint silence rules in `model/conf/model.conf` for faster finalization.
If you replace the `model/` folder, re-apply those endpoint values.
