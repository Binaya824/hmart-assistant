# Component Specifications

---

## 1. EventBus (`core/events.py`)

The central nervous system. All components communicate through this.
No component imports another component directly — only the EventBus.

### Events

| Event Name | Published By | Consumed By | Payload |
|------------|-------------|-------------|---------|
| `wake_word_detected` | WakeWordDetector | AudioRecorder | `{ confidence: float }` |
| `audio_recorded` | AudioRecorder | STTTranscriber | `{ audio: np.ndarray, sample_rate: int }` |
| `transcription_ready` | STTTranscriber | IntentRouter | `{ text: str }` |
| `intent_classified` | IntentRouter | SystemController / LLM | `Intent` object |
| `command_result` | SystemController | TTS | `{ text: str }` |
| `llm_response_ready` | OllamaClient | TTS | `{ text: str }` |
| `speak_text` | anyone | TTSSpeaker | `{ text: str }` |
| `speaking_done` | TTSSpeaker | Orchestrator | `{}` |
| `error_occurred` | anyone | Orchestrator | `{ source: str, message: str }` |
| `jarvis_idle` | Orchestrator | WakeWordDetector | `{}` |

### Interface

```python
bus = EventBus()
bus.subscribe("wake_word_detected", my_callback)
bus.publish("wake_word_detected", {"confidence": 0.92})
```

---

## 2. AudioRecorder (`stt/listener.py`)

### Responsibilities
- Open microphone stream using `sounddevice`
- Record audio frames until silence is detected or max duration reached
- Return audio as a `numpy` float32 array at 16000 Hz

### Silence Detection Algorithm
```
1. Read audio in chunks of `chunk_size` samples
2. Compute RMS amplitude of each chunk
3. If RMS < silence_threshold for >= silence_duration seconds → stop recording
4. Cap at max_record_seconds regardless
```

### Configuration

| Key | Default | Description |
|-----|---------|-------------|
| `audio.sample_rate` | 16000 | Hz — Whisper requires 16kHz |
| `audio.channels` | 1 | Mono |
| `audio.chunk_size` | 1024 | Samples per frame |
| `audio.silence_threshold` | 500 | RMS below this = silence |
| `audio.silence_duration` | 1.5 | Seconds of silence to stop |
| `audio.max_record_seconds` | 15 | Hard cutoff |

---

## 3. WakeWordDetector (`stt/wake_word.py`)

### Responsibilities
- Run a continuous lightweight audio loop in a background thread
- Feed audio frames to `openwakeword`
- Publish `wake_word_detected` event when confidence exceeds threshold
- Enforce cooldown period between detections

### Configuration

| Key | Default | Description |
|-----|---------|-------------|
| `wake_word.model` | `hey_jarvis` | openwakeword model name |
| `wake_word.threshold` | 0.5 | Confidence threshold (0–1) |
| `wake_word.cooldown_seconds` | 2.0 | Min seconds between triggers |

### Fallback
If `openwakeword` is not installed or model is missing:
→ Fall back to **push-to-talk mode** (press Enter to start recording).

---

## 4. STT Transcriber (`stt/transcriber.py`)

### Interface

```python
class BaseSTT(ABC):
    @abstractmethod
    def transcribe(self, audio: np.ndarray, sample_rate: int) -> str:
        """Returns transcribed text or empty string on failure."""
```

### Faster-Whisper Implementation

- Loads model on startup (not on each transcription)
- Input: numpy float32 array at 16000 Hz
- Output: plain text string
- On VAD (voice activity detection): filters out silence automatically
- Strips leading/trailing whitespace and punctuation artifacts

### Configuration

| Key | Default | Description |
|-----|---------|-------------|
| `stt.model` | `base` | Whisper model size |
| `stt.device` | `auto` | `cpu` or `cuda` |
| `stt.compute_type` | `int8` | Quantization |
| `stt.language` | `en` | Language code |

---

## 5. IntentRouter (`system/intent_router.py`)

### Responsibilities
- Receive a text string
- Return an `Intent` object

### Intent Data Model

```python
@dataclass
class Intent:
    type: str           # "command" | "question" | "unknown"
    command_key: str    # e.g. "open_browser" (if type == "command")
    raw_command: str    # shell command string (if LLM generated one)
    original_text: str  # original user speech
    confidence: float   # 0.0 - 1.0
```

### Classification Logic

```
Step 1 — Keyword tier (fast, no LLM):
  For each registered command, check if any of its trigger phrases
  appear in the lowercased input text.
  If match found: return Intent(type="command", command_key=matched_key, source="keyword")

Step 2 — LLM classification tier (for ambiguous input):
  Call OllamaClient.classify_intent(text).
  LLM returns JSON: { "type": "command"|"question", "command": "...", "command_key": "...", "confidence": 0.0-1.0 }
  If type="command":
    → Populate Intent with command_key or raw_command from LLM response
    → Trigger confirmation flow before any execution
  If type="question":
    → Route to OllamaClient.chat() for a conversational response

Step 3 — Fallback:
  If LLM classification fails or returns invalid JSON: default to type="question"
```

---

## 6. CommandRegistry (`system/command_registry.py`)

### Responsibilities
- Global registry mapping command keys to handler functions
- Supports registration via decorator

### How Commands Register

```python
# In any file under system/commands/
from system.command_registry import register_command

@register_command(
    key="open_browser",
    triggers=["open browser", "launch browser", "open firefox", "start firefox"],
    description="Opens the default web browser"
)
def open_browser(args: dict = None) -> str:
    import subprocess
    subprocess.Popen(['firefox'])
    return "Opening Firefox"
```

### Discovery
`command_registry.py` imports all `system/commands/*.py` files on startup.
Any function decorated with `@register_command` is automatically available.
No central list to maintain.

---

## 7. OllamaClient (`llm/ollama_client.py`)

### Interface

```python
class BaseLLM(ABC):
    @abstractmethod
    def chat(self, user_text: str, history: list[dict]) -> str:
        """Returns LLM response string for conversational questions."""

    @abstractmethod
    def classify_intent(self, text: str) -> dict:
        """
        Classifies user input as a command or question.
        Returns: { "type": "command"|"question", "command": str|None,
                   "command_key": str|None, "confidence": float }
        Defaults to type="question" if classification fails.
        """

    @abstractmethod
    def is_available(self) -> bool:
        """Returns True if LLM service is reachable."""
```

The local LLM has **two roles**:
1. **Intent classifier** — called by `IntentRouter` when keyword matching fails
2. **Question answerer** — called by `Orchestrator` when intent is `"question"`

### Conversation Format
Follows OpenAI-style message format (also what Ollama uses):

```python
[
    {"role": "system",    "content": SYSTEM_PROMPT},
    {"role": "user",      "content": "What is the capital of France?"},
    {"role": "assistant", "content": "Paris."},
    {"role": "user",      "content": "What about Germany?"},
]
```

### Configuration

| Key | Default | Description |
|-----|---------|-------------|
| `llm.model` | `mistral:7b-instruct` | Model name on Ollama |
| `llm.host` | `http://localhost:11434` | Ollama server URL |
| `llm.temperature` | 0.7 | Creativity (0=deterministic, 1=creative) |
| `llm.max_tokens` | 512 | Max response length |
| `llm.context_window` | 10 | How many past exchanges to keep |

---

## 8. Piper TTS Speaker (`tts/piper_speaker.py`)

### Interface

```python
class BaseTTS(ABC):
    @abstractmethod
    def speak(self, text: str) -> None:
        """Synthesize and play audio. Blocks until done."""

    @abstractmethod
    def speak_async(self, text: str) -> None:
        """Synthesize and play audio without blocking."""
```

### Piper Implementation
- Calls the `piper` binary as a subprocess
- Pipes text to stdin, reads raw PCM from stdout
- Plays audio using `sounddevice`
- Supports async mode via `threading.Thread`

### Configuration

| Key | Default | Description |
|-----|---------|-------------|
| `tts.model_path` | `models/en_US-lessac-medium.onnx` | Voice model |
| `tts.config_path` | `models/en_US-lessac-medium.onnx.json` | Voice config |

### Fallback
If Piper binary not found: fall back to `espeak-ng` (always installed on Ubuntu).

---

## 9. ConversationManager (`core/conversation.py`)

### Responsibilities
- Store the rolling chat history
- Truncate to `context_window` exchanges when it grows too long
- Provide history in the format expected by `BaseLLM.chat()`

### Data

```python
history: list[dict] = [
    {"role": "user",      "content": "..."},
    {"role": "assistant", "content": "..."},
    # ... up to context_window * 2 messages
]
```

---

## 10. Orchestrator (`core/orchestrator.py`)

### Responsibilities
- Initialize all components on startup
- Subscribe to all EventBus events
- Implement the state machine

### State Machine

```
IDLE
  │
  │ wake_word_detected
  ▼
LISTENING (recording audio)
  │
  │ audio_recorded
  ▼
PROCESSING (STT + intent)
  │
  │ intent_classified
  ├──[command]──▶ EXECUTING
  └──[question]─▶ THINKING (LLM)
                    │
                    ▼
                 SPEAKING (TTS)
                    │
                    │ speaking_done
                    ▼
                 IDLE
```

### Startup Sequence
1. Load config
2. Initialize logger
3. Initialize EventBus
4. Initialize all components (STT, TTS, LLM, CommandRegistry)
5. Check all components are healthy (`is_available()`)
6. Subscribe components to events
7. Start WakeWordDetector
8. Enter IDLE state
9. Run event loop
