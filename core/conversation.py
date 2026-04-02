from llm.prompts import SYSTEM_PROMPT


class Conversation:
    def __init__(self):
        self._messages: list[dict] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]

    def add_user(self, text: str):
        self._messages.append({"role": "user", "content": text})

    def add_assistant(self, text: str):
        self._messages.append({"role": "assistant", "content": text})

    def messages(self) -> list[dict]:
        return self._messages

    def reset(self):
        self._messages = [{"role": "system", "content": SYSTEM_PROMPT}]
