
from abc import ABC, abstractmethod


class AIProvider(ABC):

    @abstractmethod
    def summarize(self, content: str) -> str:
        pass
