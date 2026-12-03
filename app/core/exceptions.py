"""Requirements:
- It must inherit from Python's Exception.
- Accept message and status_code.
- Default status_code should be 400.
- Store both values as instance attributes."""


class CustomException(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
