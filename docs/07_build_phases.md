# Build Phases — Step-by-Step

Each phase produces a working, testable system.
Never move to the next phase until the current one works.

---

## Phase 1 — Foundation & LLM Setup

**Goal:** Ollama running locally, Python environment ready.

### Tasks
1. Run `setup.sh` (or manually follow steps)
2. `pip install -r requirements.txt` in a virtualenv
3. `ollama serve` in one terminal
4. `ollama pull mistral:7b-instruct`
5. Test: `ollama run mistral:7b-instruct` — chat with it directly in terminal

### Files to create
- `config.yaml`
- `requirements.txt`
- `setup.sh`
- `utils/logger.py`
- `core/config_loader.py`

### Done when
- `ollama run mistral` responds to questions in terminal
- Config loads without errors
- Logger writes to file and console

---

## Phase 2 — Text Chatbot

**Goal:** Type a question, get an LLM answer in the terminal.

### Files to create
- `llm/base.py`
- `llm/ollama_client.py`
- `llm/prompts.py`
- `core/conversation.py`
- `core/events.py`
- `main.py` (minimal: `input()` loop only)

### Test
```
You: What is the speed of light?
Jarvis: The speed of light in a vacuum is approximately 299,792 km/s.
```

### Done when
- Text chatbot works in terminal
- Conversation history is maintained (it remembers context)
- Multi-turn conversation works

---

## Phase 3 — Voice Output (TTS)

**Goal:** Jarvis speaks its answers out loud.

### Tasks
1. Download Piper binary to `bin/piper/piper`
2. Download voice model to `models/`
3. Test Piper manually: `echo "Hello" | ./bin/piper/piper --model models/en_US-lessac-medium.onnx --output-raw | aplay -r 22050 -f S16_LE -t raw -`

### Files to create
- `tts/base.py`
- `tts/piper_speaker.py`
- `tts/espeak_speaker.py` (fallback)

### Update
- `main.py` — wrap LLM response in `speaker.speak()`

### Done when
- Jarvis speaks every response aloud
- Fallback to espeak if Piper not found

---

## Phase 4 — Voice Input (STT) — Push-to-Talk

**Goal:** Press Enter to start recording, release to transcribe and respond.

### Files to create
- `utils/audio_utils.py`
- `stt/base.py`
- `stt/listener.py`
- `stt/transcriber.py`

### Update
- `main.py` — replace `input()` with push-to-talk recording

### Done when
- Press Enter → speak → Enter again (or silence) → Jarvis responds by voice
- Silence detection auto-stops recording

---

## Phase 5 — Wake Word

**Goal:** Say "Hey Jarvis" to trigger recording. No key presses.

### Files to create
- `stt/wake_word.py`
- `core/orchestrator.py` (basic version)

### Update
- `main.py` — start orchestrator with wake word enabled

### Done when
- Say "Hey Jarvis, what time is it?" → Jarvis responds by voice
- Push-to-talk fallback still works if wake word fails

---

## Phase 6 — System Commands

**Goal:** "Open Firefox", "Take a screenshot", "Volume up" all work.

### Files to create
- `system/command_registry.py`
- `system/commands/base.py`
- `system/commands/apps.py`
- `system/commands/media.py`
- `system/commands/system_ops.py`
- `system/commands/window.py`
- `system/commands/files.py`
- `system/window_manager.py`
- `system/intent_router.py`

### Update
- `core/orchestrator.py` — add intent routing

### Initial command set

| Command Key | Trigger phrases | Action |
|-------------|----------------|--------|
| `open_browser` | "open browser", "open firefox" | `firefox` |
| `open_terminal` | "open terminal", "new terminal" | `gnome-terminal` |
| `open_files` | "open files", "file manager" | `nautilus` |
| `screenshot` | "take screenshot", "screenshot" | `gnome-screenshot` |
| `volume_up` | "volume up", "louder" | `pactl +10%` |
| `volume_down` | "volume down", "quieter" | `pactl -10%` |
| `mute` | "mute", "silence" | `pactl toggle mute` |
| `lock_screen` | "lock screen", "lock" | `gnome-screensaver-command` |
| `shutdown` | "shutdown", "power off" | `shutdown -h now` (requires confirm) |
| `restart` | "restart", "reboot" | `reboot` (requires confirm) |

### Done when
- All 10 commands above work by voice
- Every command speaks its intended action and waits for confirmation before executing
- Denied commands cancel cleanly and return to IDLE

---

## Phase 7 — Full Orchestrator & Polish

**Goal:** Clean, stable, production-quality loop.

### Tasks
1. Finalize `core/orchestrator.py` with full state machine
2. Add rich terminal status display (Listening... / Thinking... / Speaking...)
3. Add structured logging for every state transition
4. Handle all error cases gracefully
5. Write final `setup.sh` that automates everything

### Done when
- System runs stably for 30+ minutes without crashing
- All errors are caught and spoken as friendly messages
- Status visible in terminal at all times

---

## Phase 8+ (Future Features)

Ideas for after v1.0 is stable:

| Feature | Description |
|---------|-------------|
| GUI overlay | Floating status indicator on screen |
| Custom wake word | Train your own "Hey Jarvis" model with Piper |
| Smart home | Integration with Home Assistant API |
| Calendar | Read/write Google Calendar or local calendar |
| Reminders | `at` or `cron` based reminder scheduling |
| Clipboard | Read clipboard contents aloud, set clipboard |
| Web search | Optional DuckDuckGo search tool for LLM |
| Multiple voices | Different TTS voices for different contexts |
| Multi-language | Whisper supports 99 languages |
| Plugin hot-reload | Add commands without restarting Jarvis |
