import logging
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from pydantic import BaseModel

from backend.config import settings

logger = logging.getLogger(__name__)


class GroqFailoverManager:
    """Manages Groq LLM calls with automatic fallback across configured API keys."""

    def __init__(self) -> None:
        self.model_name = settings.groq_model
        self.temperature = settings.temperature

    def _build_client(self, api_key: str) -> ChatGroq:
        return ChatGroq(
            api_key=api_key,
            model=self.model_name,
            temperature=self.temperature,
        )

    def invoke_text(self, system_prompt: str, user_prompt: str) -> tuple[str, str]:
        """
        Sends system + user prompts to Groq.
        Returns (response_text, active_key_label).
        Automatically tries the next key if a call fails.
        """
        keys = settings.get_available_keys()
        if not keys:
            raise RuntimeError("No Groq API keys configured. Set GROQ_API_KEY_1 in .env.")

        last_error: Exception | None = None
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        for label, api_key in keys:
            try:
                logger.info("Calling Groq (%s) using %s", self.model_name, label)
                llm = self._build_client(api_key)
                response = llm.invoke(messages)
                return str(response.content), label
            except Exception as exc:
                last_error = exc
                logger.warning("Groq call failed on %s: %s. Trying next key...", label, exc)

        raise RuntimeError(f"All configured Groq API keys failed. Last error: {last_error}")

    def invoke_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        output_schema: type[BaseModel],
    ) -> tuple[BaseModel, str]:
        """
        Sends prompts and parses the response into a Pydantic schema.
        Returns (parsed_object, active_key_label).
        Automatically tries the next key if a call fails.
        """
        keys = settings.get_available_keys()
        if not keys:
            raise RuntimeError("No Groq API keys configured. Set GROQ_API_KEY_1 in .env.")

        last_error: Exception | None = None
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        for label, api_key in keys:
            try:
                logger.info(
                    "Calling structured Groq (%s -> %s) using %s",
                    self.model_name,
                    output_schema.__name__,
                    label,
                )
                llm = self._build_client(api_key).with_structured_output(output_schema)
                result = llm.invoke(messages)
                return result, label
            except Exception as exc:
                last_error = exc
                logger.warning(
                    "Structured Groq call failed on %s: %s. Trying next key...",
                    label,
                    exc,
                )

        raise RuntimeError(
            f"All structured Groq calls failed across configured keys. Last error: {last_error}"
        )


llm_manager = GroqFailoverManager()