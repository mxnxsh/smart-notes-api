
import os
from dotenv import load_dotenv

from app.services.ai.ollama_service import OllamaService
from app.services.ai.openai_service import OpenAIService
from app.services.ai.base import AIProvider

load_dotenv()


def get_ai_provider() -> AIProvider:

    provider = os.getenv("AI_PROVIDER", "ollama").lower()

    if provider == "ollama":
        model = os.getenv("OLLAMA_MODEL", "qwen3:8b")

        return OllamaService(model=model)

    elif provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        model = os.getenv("OPENAI_MODEL")

        if not api_key or not model:
            raise ValueError(
                "OpenAI API key or model configuration missing"
            )

        return OpenAIService(
            api_key=api_key,
            model=model
        )

    else:
        raise ValueError(
            f"Unsupported AI provider: {provider}"
        )
