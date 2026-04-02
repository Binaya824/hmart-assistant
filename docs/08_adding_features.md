# How to Add Features

This document explains how to extend Jarvis without breaking anything.

---

## Adding a New Voice Command

This is the most common extension. You only need to create or edit one file.

### Steps

1. Create (or open) a file in `system/commands/`
2. Import the registry decorator
3. Write your function with the `@register_command` decorator
4. Done. No other files need to change.

### Example — Add a "clear terminal" command

```python
# system/commands/terminal_utils.py

from system.command_registry import register_command
import subprocess

@register_command(
    key="clear_terminal",
    triggers=["clear terminal", "clear screen", "clear the screen"],
    description="Clears the active terminal window"
)
def clear_terminal(args: dict = None) -> str:
    subprocess.run(['xdotool', 'key', 'ctrl+l'])
    return "Terminal cleared"
```

That's it. Restart Jarvis and it will work.

---

## Swapping the LLM Backend

Replace Ollama with llama.cpp, OpenAI, or anything else.

### Steps

1. Create a new file in `llm/` (e.g., `llm/llamacpp_client.py`)
2. Inherit from `BaseLLM`
3. Implement all three required methods: `chat()`, `classify_intent()`, and `is_available()`
4. In `core/config_loader.py`, map `llm.backend: "llamacpp"` to your new class
5. Change `config.yaml`: `llm.backend: "llamacpp"`

### Example skeleton

```python
# llm/llamacpp_client.py

from llm.base import BaseLLM

class LlamaCppClient(BaseLLM):

    def chat(self, user_text: str, history: list[dict]) -> str:
        # conversational response implementation
        pass

    def classify_intent(self, text: str) -> dict:
        # call the model to classify: command or question
        # must return: {"type": "command"|"question", "command": str|None,
        #               "command_key": str|None, "confidence": float}
        # default to {"type": "question", ...} on failure
        pass

    def is_available(self) -> bool:
        # check if llama.cpp server is running
        pass
```

---

## Swapping the STT Backend

Same pattern — inherit from `BaseSTT`.

```python
# stt/vosk_transcriber.py

from stt.base import BaseSTT
import numpy as np

class VoskTranscriber(BaseSTT):

    def transcribe(self, audio: np.ndarray, sample_rate: int) -> str:
        # vosk implementation
        pass
```

Then change `config.yaml`: `stt.backend: "vosk"`.

---

## Swapping the TTS Backend

Same pattern — inherit from `BaseTTS`.

```python
# tts/coqui_speaker.py

from tts.base import BaseTTS

class CoquiSpeaker(BaseTTS):

    def speak(self, text: str) -> None:
        # coqui TTS implementation
        pass

    def speak_async(self, text: str) -> None:
        import threading
        threading.Thread(target=self.speak, args=(text,), daemon=True).start()
```

Then change `config.yaml`: `tts.backend: "coqui"`.

---

## Adding a New Event Type

If a new feature needs to communicate between components:

1. Open `core/events.py`
2. Add the event name as a constant: `JARVIS_REMINDER_DUE = "reminder_due"`
3. Document the payload in `docs/06_data_models.md`
4. Publish: `bus.publish(JARVIS_REMINDER_DUE, {"message": "Meeting in 5 minutes"})`
5. Subscribe in any component that should respond to it

---

## Adding a New Configuration Section

1. Add the new section to `config.yaml`
2. Add a new dataclass in `core/config_loader.py`
3. Add it to `AppConfig`
4. The loader will validate it on startup

---

## Changing Jarvis's Personality

Edit `llm/prompts.py` — specifically the `SYSTEM_PROMPT` constant.

No code changes needed. Examples:
- Make Jarvis more concise: "Keep all answers under 2 sentences."
- Add a persona: "You are a British butler named Jarvis."
- Add context: "The user is a software developer. Use technical language."

---

## Testing a Component in Isolation

Because every component accepts its config at startup and communicates via the EventBus,
you can test any single component without running the full stack:

```python
# Test the LLM client alone
from core.config_loader import load_config
from llm.ollama_client import OllamaClient

config = load_config()
llm = OllamaClient(config.llm)
print(llm.chat("Hello!", history=[]))
```

```python
# Test TTS alone
from tts.piper_speaker import PiperSpeaker
from core.config_loader import load_config

config = load_config()
tts = PiperSpeaker(config.tts)
tts.speak("Hello, I am Jarvis.")
```

```python
# Test a command alone
from system.commands.apps import open_browser
result = open_browser()
print(result)
```
