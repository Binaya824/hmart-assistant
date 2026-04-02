import urllib.request
import urllib.error
import json

from llm.base import BaseLLM
from utils.logger import get_logger
from core.config_loader import get

logger = get_logger("ollama")


class OllamaClient(BaseLLM):
    def __init__(self):
        self.model = get("llm", "model", "llama3.2:latest")
        self.base_url = get("llm", "base_url", "http://localhost:11434")
        self.temperature = get("llm", "temperature", 0.7)
        logger.info(f"Ollama client ready — model: [bold]{self.model}[/bold]")

    def chat(self, messages: list[dict]) -> str:
        url = f"{self.base_url}/api/chat"
        payload = json.dumps({
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": self.temperature},
        }).encode()

        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode())
                reply = data["message"]["content"].strip()
                return reply
        except urllib.error.URLError:
            logger.error("Cannot reach Ollama. Is [bold]ollama serve[/bold] running?")
            return "Sorry, the language model is unavailable right now."
        except Exception as e:
            logger.error(f"LLM error: {e}")
            return "Something went wrong with the language model."
