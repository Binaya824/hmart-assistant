# Architecture Design

## High-Level Pipeline

```
┌─────────────────────────────────────────────────────────────┐
│                        JARVIS PIPELINE                       │
│                                                             │
│  ┌──────────┐   ┌──────────┐   ┌──────────────────────┐   │
│  │   MIC    │──▶│ WAKE     │──▶│  AUDIO RECORDER      │   │
│  │ (always) │   │ WORD     │   │  (captures utterance) │   │
│  └──────────┘   └──────────┘   └──────────┬───────────┘   │
│                                            │               │
│                                            ▼               │
│                                  ┌──────────────────┐      │
│                                  │  STT TRANSCRIBER │      │
│                                  │  (speech → text) │      │
│                                  └────────┬─────────┘      │
│                                           │                │
│                                           ▼                │
│                                  ┌──────────────────┐      │
│                                  │  INTENT ROUTER   │      │
│                                  │  (what to do?)   │      │
│                                  └────────┬─────────┘      │
│                                           │                │
│                    ┌──────────────────────┤                │
│                    │                      │                │
│                    ▼                      ▼                │
│          ┌──────────────────┐   ┌──────────────────┐      │
│          │ SYSTEM CONTROLLER│   │   LOCAL LLM      │      │
│          │ (run commands)   │   │ (intent + answer) │      │
│          └────────┬─────────┘   └────────┬─────────┘      │
│                   │                       │                │
│                   └──────────┬────────────┘                │
│                              │                             │
│                              ▼                             │
│                    ┌──────────────────┐                    │
│                    │   TTS SPEAKER    │                    │
│                    │  (text → voice)  │                    │
│                    └──────────────────┘                    │
└─────────────────────────────────────────────────────────────┘
```

---

## Layer Breakdown

### Layer 1 — Audio Input

**Responsibilities:**
- Continuously monitor microphone for the wake word
- On wake word detection, record audio until silence is detected
- Pass raw audio bytes to the STT layer

**Components:**
- `WakeWordDetector` — lightweight always-on process
- `AudioRecorder` — captures audio after wake word triggers

**Key design decision:** Wake word runs in a separate thread so it never blocks.
The main pipeline only activates after wake word fires.

---

### Layer 2 — Speech-to-Text (STT)

**Responsibilities:**
- Accept raw audio (PCM bytes or numpy array)
- Return transcribed text string

**Interface:** `BaseSTT` abstract class with a single `transcribe(audio) -> str` method.
Any STT backend implements this interface — swap without changing anything else.

---

### Layer 3 — Intent Router

**Responsibilities:**
- Accept a text string
- Decide: is this a system command or a question for the LLM?
- Return a structured `Intent` object

**Two-tier classification:**

```
Text input
    │
    ├─ Tier 1: Keyword matching (instant, no LLM cost)
    │   "open", "close", "volume", "screenshot", "shutdown"
    │   └─ if matched → dispatch to System Controller directly
    │
    └─ Tier 2: LLM classification (for ambiguous input)
        Ask Ollama to return JSON: { "type": "command"|"question", "command": "..." }
        └─ route accordingly
```

---

### Layer 4a — System Controller

**Responsibilities:**
- Accept an `Intent` with `type=command`
- Look up and execute the matching registered command
- Return a result string (success/failure message)

**Plugin registry pattern:** Commands register themselves with a decorator.
Adding a new command = one new file, zero changes to existing code.

---

### Layer 4b — Local LLM

**Responsibilities:**
- **Classify intent** — when keyword matching fails, decide if input is a command or a question (returns structured JSON)
- **Decide execution** — for ambiguous commands, generate the appropriate shell command or registry key
- **Answer questions** — accept user text + conversation history and return a conversational response

**Interface:** `BaseLLM` abstract class with `classify_intent()` and `chat()` methods. Swap Ollama for llama.cpp or any backend.

---

### Layer 5 — Text-to-Speech (TTS)

**Responsibilities:**
- Accept a text string
- Synthesize and play audio through speakers

**Interface:** `BaseTTS` abstract class with a single `speak(text)` method.

---

## Event Bus (Loose Coupling)

All layers communicate through a central `EventBus` rather than calling each other directly.
This means any layer can be replaced, mocked, or tested in isolation.

```
EventBus events:
  wake_word_detected    → triggers audio recording
  audio_recorded        → triggers STT
  transcription_ready   → triggers intent router
  intent_classified     → triggers command or LLM
  response_ready        → triggers TTS
  speaking_done         → returns to listening state
```

---

## Concurrency Model

```
Thread 1: Wake word detector (always running, lightweight)
Thread 2: Main pipeline (activated by wake word, runs once per utterance)
Thread 3: TTS playback (async, does not block next wake word detection)
```

The main event loop is `asyncio`-based. The wake word detector runs in a `ThreadPoolExecutor`
since `openwakeword` requires synchronous access to audio frames.

---

## Error Handling Strategy

| Failure | Recovery |
|---------|----------|
| Mic not found | Log error, exit with helpful message |
| Wake word model missing | Fall back to push-to-talk mode |
| STT fails / no speech | Say "I didn't catch that, please repeat" |
| Ollama not running | Log error, say "LLM unavailable" |
| Command not found | Say "I don't know how to do that yet" |
| Shell command fails | Log stderr, speak the error message |
