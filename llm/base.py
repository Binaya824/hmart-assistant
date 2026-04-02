from abc import ABC, abstractmethod


class BaseLLM(ABC):
    @abstractmethod
    def chat(self, messages: list[dict]) -> str:
        """Send a list of messages and return the assistant reply."""
        ...
