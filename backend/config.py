import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Central configuration loaded from environment variables."""

    def __init__(self) -> None:
        self.groq_api_key_1: str | None = os.getenv("GROQ_API_KEY_1")
        self.groq_api_key_2: str | None = os.getenv("GROQ_API_KEY_2")
        self.groq_model: str = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")

        raw_temp = os.getenv("LLM_TEMPERATURE", "0.4")
        try:
            self.temperature: float = float(raw_temp)
        except ValueError:
            self.temperature = 0.4

    def get_available_keys(self) -> list[tuple[str, str]]:
        """Returns configured (label, key) pairs in priority order."""
        keys: list[tuple[str, str]] = []
        if self.groq_api_key_1 and self.groq_api_key_1.strip():
            keys.append(("GROQ_API_KEY_1", self.groq_api_key_1.strip()))
        if self.groq_api_key_2 and self.groq_api_key_2.strip():
            keys.append(("GROQ_API_KEY_2", self.groq_api_key_2.strip()))
        return keys


settings = Settings()