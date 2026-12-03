
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL")

if not API_KEY:
    raise RuntimeError("OPENAI_API_KEY is missing")

if not MODEL:
    raise RuntimeError("OPENAI_MODEL is missing")

client = OpenAI(api_key=API_KEY)


def summarize_note(content: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an assistant that summarizes notes. "
                    "Create clear, concise summaries while preserving "
                    "the important information."
                )
            },
            {
                "role": "user",
                "content": f"Summarize the following note:\n\n{content}"
            }
        ],
        temperature=0.3
    )

    summary = response.choices[0].message.content

    if not summary:
        raise ValueError("AI returned an empty summary")

    return summary.strip()
