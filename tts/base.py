from abc import ABC, abstractmethod


class BaseTTS(ABC):
    @abstractmethod
    def speak(self, text: str):
        """Speak the given text aloud."""
        ...
