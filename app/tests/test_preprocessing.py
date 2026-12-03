from app.services.preprocessing_service import (
    preprocess_text,
    chunk_text
)

text = """
FastAPI is a modern Python framework.
It helps developers build APIs quickly.
Machine learning is interesting.
"""

cleaned_text = preprocess_text(text)
chunks = chunk_text(cleaned_text, chunk_size=5, overlap=1)

print("Cleaned text:", cleaned_text)
print("Chunks:", chunks)