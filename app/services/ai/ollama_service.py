
import ollama
from app.services.ai.base import AIProvider


class OllamaService(AIProvider):

    def __init__(self, model: str = "qwen3:8b"):
        self.model = model
        self.client = ollama.Client(
            host="http://localhost:11434"
        )

    def summarize(self, content: str) -> str:

        response = self.client.chat(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an assistant that summarizes notes. "
                        "Create concise summaries while preserving "
                        "important information."
                    )
                },
                {
                    "role": "user",
                    "content": f"Summarize this note:\n\n{content}"
                }
            ],
            options={
                "temperature": 0.3
            }
        )

        return response.message.content.strip()
