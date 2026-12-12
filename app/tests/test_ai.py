from app.services.ai.ai_factory import get_ai_provider

ai = get_ai_provider()

content = """
FastAPI is a Python framework for building APIs.
It supports automatic documentation using Swagger.
It uses Pydantic for request validation.
"""

summary = ai.summarize(content)

print("Generated Summary:")
print(summary)