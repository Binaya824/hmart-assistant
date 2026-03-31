# Jarvis — Technical Documentation Index

> Local AI assistant for Ubuntu. Voice-controlled. Fully offline.

---

## Documents

| # | Document | What it covers |
|---|----------|---------------|
| 01 | [Project Overview](01_project_overview.md) | Goals, non-goals, version roadmap |
| 02 | [Architecture](02_architecture.md) | System diagram, layer breakdown, concurrency, error handling |
| 03 | [Tech Stack](03_tech_stack.md) | LLM, STT, TTS, wake word — what, why, and alternatives |
| 04 | [Project Structure](04_project_structure.md) | Folder layout, file responsibilities, design patterns |
| 05 | [Component Specs](05_component_specs.md) | Detailed spec for every component (config, logic, fallbacks) |
| 06 | [Data Models](06_data_models.md) | All dataclasses passed between components |
| 07 | [Build Phases](07_build_phases.md) | Step-by-step build order, phase-by-phase done criteria |
| 08 | [Adding Features](08_adding_features.md) | How to add commands, swap backends, extend without breaking things |
| 09 | [Hardware & Setup](09_hardware_and_setup.md) | Min/recommended specs, latency expectations, manual setup steps |
| 10 | [Interface Contracts](10_interface_contracts.md) | Rules every component must follow — the "API spec" of the project |

---

## Quick Reference

### Key Files Once Built

| File | What it is |
|------|-----------|
| `main.py` | Start here |
| `config.yaml` | Change any setting here |
| `system/commands/*.py` | Add new voice commands here |
| `llm/base.py` | Swap LLM backend interface |
| `stt/base.py` | Swap STT backend interface |
| `tts/base.py` | Swap TTS backend interface |
| `core/orchestrator.py` | The main pipeline |
| `core/events.py` | Event bus — how components talk |

### Tech Stack Summary

| Layer | Tool | Local? |
|-------|------|--------|
| LLM | Ollama + Mistral 7B | ✅ Yes |
| STT | faster-whisper (Whisper base) | ✅ Yes |
| Wake Word | openwakeword | ✅ Yes |
| TTS | Piper TTS | ✅ Yes |
| Window control | wmctrl | ✅ Yes |
| Keyboard/mouse | xdotool | ✅ Yes |

---

## Start Building

Read in order: `07_build_phases.md` → `09_hardware_and_setup.md` → start Phase 1.
