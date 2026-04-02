from core.config_loader import load_config
from core.conversation import Conversation
from utils.logger import get_logger
from stt.listener import record_until_silence
from stt.transcriber import transcribe
from llm.ollama_client import OllamaClient
from tts.piper_speaker import PiperSpeaker

logger = get_logger("main")


def run():
    load_config()
    logger.info("[bold yellow]Jarvis starting...[/bold yellow]")
    logger.info("Press [bold]Ctrl+C[/bold] to stop.\n")

    llm = OllamaClient()
    tts = PiperSpeaker()
    conversation = Conversation()

    while True:
        audio = record_until_silence()
        if len(audio) == 0:
            continue

        text = transcribe(audio)
        if not text:
            continue

        conversation.add_user(text)
        logger.info("[dim]Thinking...[/dim]")

        reply = llm.chat(conversation.messages())
        conversation.add_assistant(reply)

        logger.info(f"[bold magenta]Jarvis:[/bold magenta] {reply}\n")
        tts.speak(reply)


if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        logger.info("\n[bold red]Jarvis stopped.[/bold red]")
