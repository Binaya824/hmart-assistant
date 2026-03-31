# Jarvis — Project Overview

## What Is This?

Jarvis is a fully local, voice-controlled AI assistant for Ubuntu Linux.
It listens for a wake word, transcribes your speech, understands your intent,
executes system commands or answers questions using a local LLM, and speaks back.

**No internet required. No cloud APIs. Everything runs on your machine.**

---

## Goals

| Goal | Description |
|------|-------------|
| Voice control | Open apps, run commands, manage windows by speaking |
| Question answering | Ask anything — the local LLM responds intelligently |
| Always-on listening | Responds to "Hey Jarvis" without manual triggering |
| Fully offline | All AI models run locally via Ollama + Piper + Whisper |
| Scalable | New commands, new LLM backends, new STT/TTS can be added without rewrites |

---

## Non-Goals (Out of Scope for v1)

- Web browsing automation
- GUI form-filling
- Mobile or multi-device support
- Cloud sync or remote access
- Multi-language support (English only in v1)

---

## Core Principles

1. **Swap any component without touching others** — every layer has an abstract interface
2. **Add features through plugins** — new commands register themselves, no editing core files
3. **Fail gracefully** — if STT fails, fall back to text input; if LLM is slow, say so
4. **Safe by default** — raw shell command execution requires explicit user confirmation
5. **Observable** — structured logs for every decision the system makes

---

## Version Roadmap

| Version | Features |
|---------|----------|
| v1.0 | Text chatbot (LLM only, type to interact) |
| v1.1 | + Voice output (TTS) |
| v1.2 | + Voice input (STT, push-to-talk) |
| v1.3 | + Wake word ("Hey Jarvis") |
| v1.4 | + System commands (open apps, volume, screenshots) |
| v2.0 | + GUI overlay, plugin marketplace, multi-language |
