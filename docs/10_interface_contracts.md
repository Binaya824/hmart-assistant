# Interface Contracts

These are the rules every component must follow.
If you add a new backend for any layer, it must implement these exactly.

---

## BaseSTT — Speech-to-Text Interface

```
Module: stt/base.py
Purpose: Every STT backend must implement this.
```

### Required Methods

| Method | Input | Output | Must Raise |
|--------|-------|--------|------------|
| `transcribe(audio, sample_rate)` | `np.ndarray (float32, 16kHz)`, `int` | `str` | `STTError` on failure |
| `is_available()` | — | `bool` | Never raises |
| `load_model()` | — | `None` | `ModelLoadError` if model missing |

### Guarantees the caller can rely on
- `transcribe()` always returns a string (empty string `""` if nothing was spoken, never `None`)
- `transcribe()` never returns partial results (blocking call)
- `is_available()` never raises exceptions

---

## BaseTTS — Text-to-Speech Interface

```
Module: tts/base.py
Purpose: Every TTS backend must implement this.
```

### Required Methods

| Method | Input | Output | Must Raise |
|--------|-------|--------|------------|
| `speak(text)` | `str` | `None` | `TTSError` on failure |
| `speak_async(text)` | `str` | `None` | Never (errors logged only) |
| `is_available()` | — | `bool` | Never raises |

### Guarantees the caller can rely on
- `speak()` blocks until audio has finished playing
- `speak_async()` returns immediately; playback happens in background thread
- `speak("")` is a no-op (does not error)
- Both methods strip and sanitize text before synthesis

---

## BaseLLM — Language Model Interface

```
Module: llm/base.py
Purpose: Every LLM backend must implement this.
```

### Required Methods

| Method | Input | Output | Must Raise |
|--------|-------|--------|------------|
| `chat(user_text, history)` | `str`, `list[dict]` | `str` | `LLMError` on failure |
| `classify_intent(text)` | `str` | `dict` | `LLMError` on failure |
| `is_available()` | — | `bool` | Never raises |

### History Format (OpenAI-compatible)
```python
history = [
    {"role": "system",    "content": "You are Jarvis..."},
    {"role": "user",      "content": "What is Python?"},
    {"role": "assistant", "content": "Python is a programming language..."},
]
```

### classify_intent() Return Format
```python
{
    "type": "command",           # "command" | "question"
    "command": "firefox",        # shell command or None
    "command_key": "open_browser",  # registry key or None
    "confidence": 0.92
}
```

### Guarantees
- `chat()` always returns a non-empty string on success
- `classify_intent()` always returns a valid dict with all keys (defaults to `type="question"` if unsure)
- `is_available()` checks if the server is reachable, does not start it

---

## BaseCommand — Command Plugin Interface

```
Module: system/commands/base.py
Purpose: Every command plugin must follow this pattern.
```

### Decorator Contract

```python
@register_command(
    key="unique_key",           # str, unique across all commands
    triggers=["phrase 1", ...], # list[str], lowercase phrases that activate this
    description="...",          # str, one-line human description
    requires_confirmation=False # bool, True for destructive operations
)
def my_command(args: dict = None) -> str:
    """
    Returns: human-readable result string to be spoken by TTS.
    Raises: CommandError on failure.
    """
```

### Rules for Command Functions
1. Return a short string describing what happened (e.g., `"Opening Firefox"`)
2. Raise `CommandError` (never `Exception`) if something went wrong
3. Never block for more than `system.max_command_timeout` seconds
4. Never import from `core/`, `stt/`, `tts/`, or `llm/` (no circular dependencies)
5. Set `requires_confirmation=True` for anything destructive (shutdown, delete, etc.)

---

## CommandRegistry Interface

```
Module: system/command_registry.py
```

### Methods

| Method | Input | Output |
|--------|-------|--------|
| `register(key, triggers, fn, ...)` | strings + callable | `None` |
| `lookup(text)` | `str` | `RegisteredCommand` or `None` |
| `get(key)` | `str` | `RegisteredCommand` or `None` |
| `list_all()` | — | `list[RegisteredCommand]` |

`lookup(text)` checks if any trigger phrase appears in the input text.
Returns the first match. If no match, returns `None`.

---

## EventBus Interface

```
Module: core/events.py
```

### Methods

| Method | Input | Output |
|--------|-------|--------|
| `subscribe(event, callback)` | `str`, `callable` | `None` |
| `unsubscribe(event, callback)` | `str`, `callable` | `None` |
| `publish(event, payload)` | `str`, `dict` | `None` |
| `publish_async(event, payload)` | `str`, `dict` | `None` |

### Rules
- Callbacks must be non-blocking (< 10ms) — use `publish_async` for heavy work
- `publish()` calls all callbacks synchronously in subscription order
- `publish_async()` dispatches callbacks in the threadpool
- Errors in callbacks are caught, logged, and do not propagate

---

## Custom Exceptions

```
jarvis/
└── exceptions.py    (one file for all custom exceptions)

JarvisError           (base for all errors)
├── STTError          (transcription failed)
├── TTSError          (speech synthesis failed)
├── LLMError          (model call failed)
├── CommandError      (command execution failed)
├── WakeWordError     (wake word detection failed)
├── ModelLoadError    (model file not found/corrupt)
└── ConfigError       (invalid config.yaml)
```
