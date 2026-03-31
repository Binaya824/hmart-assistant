# Hardware Requirements & Setup Guide

---

## Minimum vs Recommended Hardware

| Spec | Minimum (Usable) | Recommended (Comfortable) | Ideal (Fast) |
|------|-----------------|--------------------------|--------------|
| CPU | 4-core x86-64 (2018+) | 6-8 core modern CPU | 8+ core, Ryzen 5/Core i5+ |
| RAM | 8 GB | 16 GB | 32 GB |
| GPU | None | None | NVIDIA 6GB+ VRAM (CUDA) |
| Storage | 15 GB free | 30 GB free SSD | 50 GB NVMe SSD |
| Microphone | Any USB/3.5mm | USB headset | Directional USB mic |
| OS | Ubuntu 22.04 | Ubuntu 22.04 / 24.04 | Ubuntu 24.04 |

---

## Realistic Performance Expectations

### CPU-only (No GPU) — 16 GB RAM

| Step | Latency |
|------|---------|
| Wake word detection | Real-time, < 50ms |
| STT (base model, 3s speech) | ~1.5 seconds |
| LLM response (Mistral 7B, short) | 8–20 seconds |
| TTS (Piper, one sentence) | ~0.3 seconds |
| **Total round trip** | **~10–22 seconds** |

### With NVIDIA RTX 3060 (12 GB VRAM)

| Step | Latency |
|------|---------|
| Wake word detection | Real-time |
| STT (small model, 3s speech) | ~0.3 seconds |
| LLM response (Mistral 7B, short) | 2–4 seconds |
| TTS (Piper) | ~0.2 seconds |
| **Total round trip** | **~3–5 seconds** |

---

## GPU Setup (Optional but Recommended)

If you have an NVIDIA GPU:

```bash
# Install CUDA (Ubuntu 22.04 example)
wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-keyring_1.1-1_all.deb
sudo dpkg -i cuda-keyring_1.1-1_all.deb
sudo apt-get update
sudo apt-get -y install cuda-toolkit-12-3

# Verify
nvidia-smi
nvcc --version
```

Ollama and faster-whisper both auto-detect CUDA — no code changes needed.

For faster-whisper with GPU, change `config.yaml`:
```yaml
stt:
  device: "cuda"
  compute_type: "float16"
```

---

## Manual Setup Steps (Without setup.sh)

### 1. System packages
```bash
sudo apt-get update
sudo apt-get install -y portaudio19-dev ffmpeg wmctrl xdotool pulseaudio-utils python3-pip python3-venv
```

### 2. Python environment
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Ollama
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama serve   # run in a separate terminal or as a service
ollama pull mistral:7b-instruct
```

### 4. Piper TTS binary
```bash
mkdir -p bin
wget https://github.com/rhasspy/piper/releases/download/2023.11.14-2/piper_linux_x86_64.tar.gz -O /tmp/piper.tar.gz
tar -xzf /tmp/piper.tar.gz -C bin/
```

### 5. Piper voice model
```bash
mkdir -p models
# Download from Hugging Face (en_US-lessac-medium)
wget "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx" -O models/en_US-lessac-medium.onnx
wget "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json" -O models/en_US-lessac-medium.onnx.json
```

### 6. Test each component
```bash
# Test Ollama
ollama run mistral:7b-instruct "Hello"

# Test Piper
echo "Hello, I am Jarvis." | ./bin/piper/piper --model models/en_US-lessac-medium.onnx --output-raw | aplay -r 22050 -f S16_LE -t raw -

# Test microphone
python3 -c "import sounddevice as sd; print(sd.query_devices())"
```

---

## Running Ollama as a Systemd Service (Auto-start)

```bash
sudo systemctl enable ollama
sudo systemctl start ollama
sudo systemctl status ollama
```

This starts Ollama automatically on boot. No need to run `ollama serve` manually.

---

## Microphone Tips

- **Built-in laptop mic:** Works but picks up keyboard noise. Fine for testing.
- **USB headset:** Best for daily use — directional, rejects background noise.
- **Smart speaker (no):** These send audio to the cloud.
- **USB condenser mic:** Best audio quality, good if at a desk.

To list available microphones:
```bash
python3 -c "import sounddevice as sd; print(sd.query_devices())"
```

To set a specific mic device, change `config.yaml` (device index from above list):
```yaml
audio:
  input_device: 2    # device index, or "default"
```
