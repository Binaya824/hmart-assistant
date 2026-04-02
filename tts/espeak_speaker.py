import subprocess
import threading

from tts.base import BaseTTS
from utils.logger import get_logger
from core.config_loader import get

logger = get_logger("tts")


class EspeakSpeaker(BaseTTS):
    def __init__(self):
        self.voice = get("tts", "espeak_voice", "en+m3")
        self.speed = get("tts", "espeak_speed", 160)
        self.pitch = get("tts", "espeak_pitch", 20)
        self.amplitude = get("tts", "espeak_amplitude", 150)
        self._lock = threading.Lock()

        # Pre-warm: spawn a silent call so the first real reply has no delay
        threading.Thread(target=self._run, args=(" ",), daemon=True).start()
        logger.info(f"espeak-ng TTS ready — voice: [bold]{self.voice}[/bold]")

    def _run(self, text: str):
        with self._lock:
            try:
                subprocess.run(
                    [
                        "espeak-ng",
                        "-v", self.voice,
                        "-s", str(self.speed),
                        "-p", str(self.pitch),
                        "-a", str(self.amplitude),
                        "-g", "5",   # slight gap between words (smoother flow)
                        text,
                    ],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except FileNotFoundError:
                logger.error("espeak-ng not found. Run: [bold]sudo apt install espeak-ng[/bold]")
            except subprocess.CalledProcessError as e:
                logger.error(f"TTS error: {e}")

    def speak(self, text: str):
        if not text:
            return
        # Run in background thread — main loop stays responsive
        threading.Thread(target=self._run, args=(text,), daemon=True).start()
