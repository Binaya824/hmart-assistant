# Data Models

All data passed between components uses these defined structures.
Using `dataclasses` — no external dependencies needed.

---

## Intent

Produced by: `IntentRouter`
Consumed by: `Orchestrator` → `SystemController` or `OllamaClient`

```python
@dataclass
class Intent:
    type: str           # "command" | "question" | "unknown"
    command_key: str    # registry key e.g. "open_browser" (empty if question)
    raw_command: str    # shell command string if LLM generated one (else empty)
    original_text: str  # original transcribed user text
    confidence: float   # classification confidence 0.0–1.0
    source: str         # "keyword" | "llm" | "fallback"
```

---

## AudioChunk

Produced by: `AudioRecorder`
Consumed by: `STTTranscriber`

```python
@dataclass
class AudioChunk:
    audio: np.ndarray   # float32 array, mono
    sample_rate: int    # always 16000 Hz
    duration_seconds: float
    recorded_at: float  # unix timestamp
```

---

## TranscriptionResult

Produced by: `STTTranscriber`
Consumed by: `IntentRouter`

```python
@dataclass
class TranscriptionResult:
    text: str           # cleaned transcribed text
    confidence: float   # Whisper avg log probability, converted to 0–1
    language: str       # detected language code e.g. "en"
    duration_seconds: float
```

---

## CommandResult

Produced by: `SystemController`
Consumed by: `TTSSpeaker` (via EventBus `speak_text` event)

```python
@dataclass
class CommandResult:
    success: bool
    message: str        # human-readable result to speak
    command_key: str    # which command was run
    stdout: str         # raw stdout if shell command
    stderr: str         # raw stderr if shell command
```

---

## LLMResponse

Produced by: `OllamaClient`
Consumed by: `TTSSpeaker` (via EventBus `speak_text` event)

```python
@dataclass
class LLMResponse:
    text: str           # response to speak/display
    model: str          # which model produced this
    input_tokens: int
    output_tokens: int
    duration_ms: float  # how long it took
```

---

## JarvisState

The state machine state. Used internally by `Orchestrator`.

```python
from enum import Enum

class JarvisState(Enum):
    IDLE        = "idle"        # waiting for wake word
    LISTENING   = "listening"   # recording audio
    PROCESSING  = "processing"  # STT + intent classification
    CONFIRMING  = "confirming"  # asking user to confirm a command before execution
    EXECUTING   = "executing"   # running a system command (after confirmation)
    THINKING    = "thinking"    # waiting for LLM response (question path)
    SPEAKING    = "speaking"    # TTS is playing
    ERROR       = "error"       # something went wrong, recovering
```

---

## AppConfig

Loaded from `config.yaml` by `core/config_loader.py`.
Passed to components at startup — they don't read the file directly.

```python
@dataclass
class LLMConfig:
    backend: str
    model: str
    host: str
    temperature: float
    max_tokens: int
    context_window: int

@dataclass
class STTConfig:
    backend: str
    model: str
    language: str
    device: str
    compute_type: str

@dataclass
class TTSConfig:
    backend: str
    model_path: str
    config_path: str
    output_device: str

@dataclass
class WakeWordConfig:
    enabled: bool
    model: str
    threshold: float
    cooldown_seconds: float

@dataclass
class AudioConfig:
    sample_rate: int
    channels: int
    chunk_size: int
    silence_threshold: int
    silence_duration: float
    max_record_seconds: int

@dataclass
class SystemConfig:
    shell: str
    safe_mode: bool
    max_command_timeout: int

@dataclass
class AppConfig:
    jarvis_name: str
    llm: LLMConfig
    stt: STTConfig
    tts: TTSConfig
    wake_word: WakeWordConfig
    audio: AudioConfig
    system: SystemConfig
```

---

## Event Payloads

Events are plain Python dicts. These are the expected schemas:

```python
# wake_word_detected
{"confidence": float}

# audio_recorded
{"chunk": AudioChunk}

# transcription_ready
{"result": TranscriptionResult}

# intent_classified
{"intent": Intent}

# confirmation_required  (published by SystemController, consumed by Orchestrator)
{"action_description": str, "command_key": str, "intent": Intent}

# confirmation_received  (published by Orchestrator after listening for yes/no)
{"confirmed": bool}

# command_result
{"result": CommandResult}

# llm_response_ready
{"response": LLMResponse}

# speak_text
{"text": str, "priority": int}   # priority: 1=normal, 0=interrupt

# speaking_done
{}

# error_occurred
{"source": str, "message": str, "recoverable": bool}

# jarvis_idle
{}
```
