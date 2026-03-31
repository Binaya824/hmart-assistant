# Technology Stack — Selection & Rationale

## LLM: Ollama

**What it is:** A local model runner that wraps `llama.cpp` under the hood, manages model downloads, and exposes a REST API at `http://localhost:11434`.

**Why Ollama over alternatives:**

| Option | Pro | Con | Decision |
|--------|-----|-----|----------|
| **Ollama** | Simple install, auto model management, REST API, swap models instantly | Requires separate `ollama serve` process | ✅ **Chosen** |
| llama.cpp (raw) | Maximum control, no extra process | Manual model management, more setup | Skip for v1 |
| LM Studio | GUI, easy | GUI-only, hard to script | Skip |
| GPT4All | Easy UI | Less flexible API | Skip |

**Chosen models by RAM:**

| RAM | Model | Why |
|-----|-------|-----|
| 16 GB+ | `mistral:7b-instruct` | Best quality/speed balance at 7B |
| 8 GB | `llama3.2:3b` | Fast, very capable for 3B |
| 4–6 GB | `qwen2.5:1.5b` | Smallest useful model |

**How to swap models:** Change `llm.model` in `config.yaml`. Zero code changes.

---

## Speech-to-Text: Faster-Whisper

**What it is:** A reimplementation of OpenAI Whisper using CTranslate2, optimized for CPU and GPU.

**Why Faster-Whisper over alternatives:**

| Option | Speed (CPU) | Accuracy | Offline | Decision |
|--------|-------------|----------|---------|----------|
| **faster-whisper** | 4× faster than Whisper | Same accuracy | ✅ | ✅ **Chosen** |
| openai-whisper | Baseline | Good | ✅ | Too slow |
| vosk | Very fast | Lower | ✅ | Worse accuracy |
| Google STT | Fast | Excellent | ❌ | Needs internet |
| DeepSpeech | Fast | Decent | ✅ | Unmaintained |

**Model size vs quality tradeoff:**

| Model | Disk | RAM | CPU Speed | Accuracy | Use when |
|-------|------|-----|-----------|----------|----------|
| `tiny` | 75 MB | ~400 MB | Very fast | Acceptable | Very low RAM |
| `base` | 145 MB | ~500 MB | Fast | Good | Default start |
| `small` | 466 MB | ~1 GB | Medium | Better | Upgrade path |
| `medium` | 1.5 GB | ~2 GB | Slow (CPU) | Best | GPU only |

**Default:** `base` — good balance, fast enough on CPU.

---

## Wake Word: OpenWakeWord

**What it is:** A local, free wake word detection library. Detects phrases like "Hey Jarvis" with low CPU usage.

**Why OpenWakeWord:**
- Completely free and local (no Picovoice license)
- Pre-trained models for "Hey Jarvis", "Hey Mycroft", and custom
- Runs in real-time on CPU at minimal load (~1–2%)
- Python-native

**Alternative:** Porcupine (Picovoice) — better accuracy, but requires a paid license for custom wake words.

---

## Text-to-Speech: Piper TTS

**What it is:** A fast, local neural TTS engine designed for embedded/offline use. Developed by the Home Assistant / Rhasspy team.

**Why Piper over alternatives:**

| Option | Speed | Voice Quality | Offline | Size | Decision |
|--------|-------|---------------|---------|------|----------|
| **Piper** | Very fast | Natural | ✅ | ~60 MB/voice | ✅ **Chosen** |
| Coqui TTS | Medium | Excellent | ✅ | 500 MB+ | Future option |
| espeak-ng | Instant | Robotic | ✅ | Small | Fallback only |
| Festival | Fast | OK | ✅ | Medium | Old, limited |
| Google TTS | Fast | Excellent | ❌ | Cloud | No internet |

**Recommended voice:** `en_US-lessac-medium` — natural-sounding male voice, fast.

---

## System Control: subprocess + wmctrl + xdotool

**subprocess (Python stdlib):**
- Open any application: `subprocess.Popen(['firefox'])`
- Run shell commands
- Capture output

**wmctrl:**
- List open windows
- Focus, move, resize windows by name
- Install: `sudo apt install wmctrl`

**xdotool:**
- Simulate keyboard input and mouse clicks
- Send key combinations (Ctrl+C, Alt+Tab, etc.)
- Install: `sudo apt install xdotool`

**pactl / amixer:**
- Control system volume
- Part of PulseAudio/ALSA utils

---

## Audio I/O: sounddevice + numpy

**sounddevice:**
- Python bindings for PortAudio
- Records from mic, plays through speakers
- Works with numpy arrays directly
- Cross-platform (important for future macOS support)

**numpy:**
- Audio is just float arrays
- Used for silence detection, audio level monitoring, format conversion

---

## Configuration: PyYAML

Single `config.yaml` file for all settings.
Every tunable value lives here — no magic numbers in code.

---

## Logging: rich + Python logging

**rich:** Colored, formatted terminal output for status messages.
**Python logging:** Structured file logging with rotation.

---

## Full Dependency Map

```
jarvis/
├── ollama (Python SDK)        ← talks to Ollama server
├── faster-whisper             ← STT
├── openwakeword               ← wake word
├── sounddevice + numpy        ← audio I/O
├── scipy                      ← audio resampling
├── PyYAML                     ← config parsing
├── rich                       ← pretty terminal output
├── requests                   ← HTTP fallback
└── python-dotenv              ← .env file support

System (apt):
├── ollama                     ← LLM server (installed via curl script)
├── piper                      ← TTS binary (downloaded from GitHub)
├── wmctrl                     ← window management
├── xdotool                    ← keyboard/mouse simulation
├── portaudio19-dev            ← required by sounddevice
├── ffmpeg                     ← audio format conversion
└── pulseaudio-utils (pactl)   ← volume control
```
