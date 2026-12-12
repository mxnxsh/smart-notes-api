
from openai import OpenAI
from app.services.ai.base import AIProvider


class OpenAIService(AIProvider):

    def __init__(
        self,
        api_key: str,
        model: str
    ):
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def summarize(self, content: str) -> str:

        response = self.client.chat.completions.create(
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
            temperature=0.3
        )

        summary = response.choices[0].message.content

        if not summary:
            raise ValueError("AI returned an empty summary")

        return summary.strip()
