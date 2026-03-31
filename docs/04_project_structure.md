# Project Structure

```
jarvis/
│
├── main.py                          # Entry point — start everything from here
├── config.yaml                      # All tunable settings (edit this, not code)
├── requirements.txt                 # Python dependencies
├── setup.sh                         # One-shot automated setup script
├── .env.example                     # Template for secrets (future use)
│
├── docs/                            # Technical documentation (this folder)
│   ├── 01_project_overview.md
│   ├── 02_architecture.md
│   ├── 03_tech_stack.md
│   ├── 04_project_structure.md      ← you are here
│   ├── 05_component_specs.md
│   ├── 06_data_models.md
│   ├── 07_build_phases.md
│   └── 08_adding_features.md
│
├── core/                            # Central wiring — pipeline and events
│   ├── __init__.py
│   ├── orchestrator.py              # Main pipeline loop (ties everything together)
│   ├── conversation.py              # Chat history management
│   ├── events.py                    # EventBus — pub/sub between layers
│   └── config_loader.py            # Loads and validates config.yaml
│
├── stt/                             # Speech-to-Text layer
│   ├── __init__.py
│   ├── base.py                      # Abstract interface BaseSTT
│   ├── listener.py                  # Microphone capture, silence detection
│   ├── transcriber.py               # faster-whisper implementation
│   └── wake_word.py                 # openwakeword — detects "Hey Jarvis"
│
├── tts/                             # Text-to-Speech layer
│   ├── __init__.py
│   ├── base.py                      # Abstract interface BaseTTS
│   ├── piper_speaker.py             # Piper TTS implementation
│   └── espeak_speaker.py            # espeak fallback (always available on Ubuntu)
│
├── llm/                             # Language Model layer
│   ├── __init__.py
│   ├── base.py                      # Abstract interface BaseLLM
│   ├── ollama_client.py             # Ollama implementation
│   └── prompts.py                   # System prompt, few-shot examples
│
├── system/                          # System control layer
│   ├── __init__.py
│   ├── intent_router.py             # Classifies: command vs. question
│   ├── command_registry.py          # Plugin registry — commands self-register here
│   ├── window_manager.py            # wmctrl + xdotool helpers
│   │
│   └── commands/                    # Individual command plugins
│       ├── __init__.py
│       ├── base.py                  # Abstract Command class
│       ├── apps.py                  # open/close applications
│       ├── media.py                 # volume, brightness, media playback
│       ├── system_ops.py            # shutdown, restart, screenshot, lock
│       ├── window.py                # focus, move, resize windows
│       └── files.py                 # open files and folders
│
├── utils/                           # Shared utilities
│   ├── __init__.py
│   ├── audio_utils.py               # Audio format conversion, resampling
│   └── logger.py                    # Structured logging setup
│
├── models/                          # Downloaded model files (git-ignored)
│   ├── en_US-lessac-medium.onnx     # Piper voice model
│   └── en_US-lessac-medium.onnx.json
│
└── logs/                            # Runtime logs (git-ignored)
    └── jarvis.log
```

---

## File Responsibility Summary

| File | Responsibility | Modify when... |
|------|---------------|----------------|
| `main.py` | Start the app, parse CLI args | Adding startup flags |
| `config.yaml` | All settings | Changing any config value |
| `core/orchestrator.py` | Runs the pipeline | Changing pipeline order |
| `core/events.py` | Event bus | Adding new event types |
| `core/conversation.py` | Chat history | Changing memory behavior |
| `stt/base.py` | STT interface contract | Never (or very rarely) |
| `stt/transcriber.py` | faster-whisper logic | Upgrading STT backend |
| `stt/wake_word.py` | Wake word detection | Changing wake word engine |
| `tts/base.py` | TTS interface contract | Never |
| `tts/piper_speaker.py` | Piper TTS logic | Upgrading TTS backend |
| `llm/base.py` | LLM interface contract | Never |
| `llm/ollama_client.py` | Ollama API calls | Upgrading LLM backend |
| `llm/prompts.py` | System prompt text | Tuning Jarvis's personality |
| `system/intent_router.py` | command vs. question decision | Tuning classification |
| `system/command_registry.py` | Plugin registry | Never (add commands, not this) |
| `system/commands/*.py` | Individual commands | Adding new commands here only |

---

## Key Design Patterns Used

### 1. Abstract Base Classes (Interfaces)
Every major layer (`stt/base.py`, `tts/base.py`, `llm/base.py`) defines a Python `ABC`.
All concrete implementations inherit from it.
The orchestrator only knows about the abstract interface — never the concrete class.

```
BaseLLM (abstract)
    └── OllamaClient (concrete v1)
    └── LlamaCppClient (concrete v2, future)
    └── OpenAIClient (concrete, future)
```

### 2. Plugin Registry for Commands
Commands register themselves using a `@register_command` decorator.
The registry discovers them automatically — no central list to maintain.

```python
# In system/commands/apps.py — this is all you need to add a new command:
@register_command(triggers=["open browser", "launch firefox"])
def open_browser():
    subprocess.Popen(['firefox'])
    return "Opening Firefox"
```

### 3. EventBus (Pub/Sub)
Layers publish events and subscribe to events.
They never import each other directly.
This means you can add, remove, or mock any layer without touching others.

### 4. Config-Driven
No magic numbers or hardcoded paths in code.
Everything reads from `config.yaml` via `core/config_loader.py`.
Change behavior by editing config, not code.
