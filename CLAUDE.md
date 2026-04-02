# Jarvis — Claude Code Guide

## Project Overview

Jarvis is a **fully local, offline voice-controlled AI assistant** for Ubuntu Linux.
It listens for "Hey Jarvis", transcribes speech, routes intent, executes system commands or answers questions via a local LLM, and speaks back.

**No cloud APIs. No internet required. Everything runs on-device.**

---

## Architecture

```
Mic → WakeWord → AudioRecorder → STT → IntentRouter → SystemController | LLM → TTS
```

All layers communicate through a central **EventBus** (`core/events.py`). Components never import each other directly — they publish and subscribe to events.

### Key Design Patterns

1. **Abstract base classes** — every major layer (`stt/base.py`, `tts/base.py`, `llm/base.py`) is an ABC. The orchestrator only knows the abstract interface. Swap backends without touching anything else.
2. **Plugin registry** — commands in `system/commands/*.py` self-register with `@register_command`. No central list to maintain.
3. **EventBus (pub/sub)** — loose coupling between all layers. Mock or replace any layer without touching others.
4. **Config-driven** — all tunable values live in `config.yaml`. No magic numbers in code.

---

## Project Structure

```
jarvis/
├── main.py                     # Entry point
├── config.yaml                 # All settings (edit this, not code)
├── requirements.txt
├── setup.sh
│
├── core/
│   ├── orchestrator.py         # Main pipeline state machine
│   ├── conversation.py         # Chat history management
│   ├── events.py               # EventBus — pub/sub hub
│   └── config_loader.py        # Loads/validates config.yaml
│
├── stt/
│   ├── base.py                 # BaseSTT abstract class
│   ├── listener.py             # Mic capture + silence detection
│   ├── transcriber.py          # faster-whisper implementation
│   └── wake_word.py            # openwakeword "Hey Jarvis"
│
├── tts/
│   ├── base.py                 # BaseTTS abstract class
│   ├── piper_speaker.py        # Piper TTS (primary)
│   └── espeak_speaker.py       # espeak fallback
│
├── llm/
│   ├── base.py                 # BaseLLM abstract class
│   ├── ollama_client.py        # Ollama REST API client
│   └── prompts.py              # System prompt + few-shot examples
│
├── system/
│   ├── intent_router.py        # Command vs. question classification (uses LLM)
│   ├── command_registry.py     # Plugin registry
│   ├── window_manager.py       # wmctrl + xdotool helpers
│   └── commands/               # One file per command group
│       ├── base.py             # Abstract Command class
│       ├── apps.py             # open/close applications
│       ├── media.py            # volume, brightness
│       ├── system_ops.py       # shutdown, screenshot, lock
│       ├── window.py           # window focus/move/resize
│       └── files.py            # open files/folders
│
├── utils/
│   ├── audio_utils.py          # Audio format conversion
│   └── logger.py               # Structured logging setup
│
├── models/                     # Downloaded model files (git-ignored)
└── logs/                       # Runtime logs (git-ignored)
```

---

## Tech Stack

| Layer | Library | Notes |
|-------|---------|-------|
| LLM | Ollama (`ollama` SDK) | REST API at `localhost:11434` |
| STT | `faster-whisper` | Default model: `base` |
| Wake Word | `openwakeword` | "hey_jarvis" model |
| TTS | Piper (binary) + `sounddevice` | Fallback: `espeak-ng` |
| Audio I/O | `sounddevice` + `numpy` | 16kHz mono |
| Config | `PyYAML` | `config.yaml` |
| Logging | `rich` + Python `logging` | |
| System control | `subprocess`, `wmctrl`, `xdotool` | apt packages |

**Chosen LLM models by RAM:**
- 16 GB+: `mistral:7b-instruct`
- 8 GB: `llama3.2:3b`
- 4–6 GB: `qwen2.5:1.5b`

---

## Build Phases

Work phase by phase — never skip ahead until the current phase is working end-to-end.

| Phase | Goal | Key Files |
|-------|------|-----------|
| 1 | Ollama + Python env ready | `config.yaml`, `requirements.txt`, `setup.sh`, `utils/logger.py`, `core/config_loader.py` |
| 2 | Text chatbot (type → LLM → terminal) | `llm/`, `core/conversation.py`, `core/events.py`, `main.py` |
| 3 | Voice output (LLM answer → spoken) | `tts/` |
| 4 | Voice input push-to-talk (press Enter → record → respond) | `stt/` (no wake word yet) |
| 5 | Wake word ("Hey Jarvis" → record → respond) | `stt/wake_word.py`, `core/orchestrator.py` |
| 6 | System commands (open apps, volume, screenshot) | `system/` |
| 7 | Full orchestrator + polish + error handling | finalize `core/orchestrator.py` |

---

## Intent Router — How It Decides What To Do

The `IntentRouter` uses **both keyword matching and the local LLM** to classify user input.

### Classification Flow

```
User text input
    │
    ├─ Tier 1: Keyword matching (instant, no LLM cost)
    │   Check each registered command's trigger phrases against lowercased input.
    │   If matched → dispatch to SystemController directly.
    │
    └─ Tier 2: LLM classification (for ambiguous input)
        Ask Ollama to return JSON:
        { "type": "command" | "question", "command": "..." }
        │
        ├─ type = "command"  → dispatch to SystemController
        └─ type = "question" → dispatch to LLM for conversational response

Fallback: if LLM classification fails → default to type="question"
```

The local LLM serves dual roles:
- **Intent classifier** — decides if input is a command or a question
- **Question answerer** — generates conversational responses

---

## Command Execution — Confirmation Required

**Every system command must ask for user confirmation before executing — no exceptions.**

The flow for any command:
1. Intent classified as `command`
2. Jarvis **speaks the action** it is about to take: _"You want me to open Firefox. Shall I proceed?"_
3. User responds with "yes" / "no" (or equivalent)
4. Only if confirmed → execute
5. If denied → cancel and return to IDLE

This applies to all commands: opening apps, changing volume, taking screenshots, shutdown, restart, everything.

---

## Adding a New Command (Plugin Pattern)

Create or edit a file in `system/commands/`. This is all you need:

```python
from system.command_registry import register_command

@register_command(
    key="open_browser",
    triggers=["open browser", "launch browser", "open firefox"],
    description="Opens the default web browser"
)
def open_browser(args: dict = None) -> str:
    import subprocess
    subprocess.Popen(['firefox'])
    return "Opening Firefox"
```

Zero changes to any other file. The registry auto-discovers it.

---

## Adding a New STT/TTS/LLM Backend

1. Create a new file in the relevant layer directory (`stt/`, `tts/`, `llm/`)
2. Inherit from the abstract base class (`BaseSTT`, `BaseTTS`, `BaseLLM`)
3. Implement all abstract methods
4. Update `config.yaml` to point to the new backend
5. Update the orchestrator factory if needed

---

## EventBus Events

| Event | Publisher | Consumer | Payload |
|-------|-----------|----------|---------|
| `wake_word_detected` | WakeWordDetector | AudioRecorder | `{confidence: float}` |
| `audio_recorded` | AudioRecorder | STTTranscriber | `{audio: ndarray, sample_rate: int}` |
| `transcription_ready` | STTTranscriber | IntentRouter | `{text: str}` |
| `intent_classified` | IntentRouter | SystemController / LLM | `Intent` object |
| `confirmation_required` | SystemController | Orchestrator | `{action: str, command_key: str}` |
| `confirmation_received` | Orchestrator | SystemController | `{confirmed: bool}` |
| `response_ready` | SystemController / LLM | TTSSpeaker | `{text: str}` |
| `speaking_done` | TTSSpeaker | Orchestrator | `{}` |
| `error_occurred` | anyone | Orchestrator | `{source: str, message: str}` |

---

## Orchestrator State Machine

```
IDLE → [wake_word_detected] → LISTENING → [audio_recorded] → PROCESSING
  → [intent=command] → CONFIRMING → [confirmed=yes] → EXECUTING → SPEAKING → IDLE
                                  → [confirmed=no]  → SPEAKING ("Cancelled") → IDLE
  → [intent=question] → THINKING → SPEAKING → IDLE
```

---

## Error Handling

| Failure | Recovery |
|---------|----------|
| Mic not found | Log error, exit with helpful message |
| Wake word model missing | Fall back to push-to-talk |
| STT fails / no speech | Say "I didn't catch that, please repeat" |
| Ollama not running | Say "LLM unavailable" |
| Command not found | Say "I don't know how to do that yet" |
| Shell command fails | Log stderr, speak the error |
| Confirmation not understood | Re-ask once, then cancel |

---

## Key Rules

- **Never hardcode values** — all config goes in `config.yaml`
- **Never import one layer from another** — use the EventBus
- **Never edit `command_registry.py`** to add commands — use `@register_command` in `system/commands/*.py`
- **Never touch base classes** (`stt/base.py`, `tts/base.py`, `llm/base.py`) — they are interface contracts
- **Always confirm before executing any command** — speak the action and wait for "yes"
- **Structured logs** for every state transition in the orchestrator

---

## Development Workflow

```bash
# 1. Activate virtualenv
source venv/bin/activate

# 2. Start Ollama server (separate terminal)
ollama serve

# 3. Run Jarvis
python main.py

# 4. Run with text-only mode (no audio)
python main.py --text-only

# 5. Run with push-to-talk (no wake word)
python main.py --push-to-talk
```

---

## Current Status

Starting from scratch. No source files exist yet — only documentation in `docs/`.
Begin at **Phase 1**.
