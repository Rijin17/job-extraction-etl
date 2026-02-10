from abc import ABC, abstractmethod
from typing import List
from .models import Job

class BaseSource(ABC):
    def __init__(self, source_id: int):
        self.source_id = source_id

    @abstractmethod
    def fetch_jobs(self) -> List[Job]:
        """
        Connects to the source and returns a list of Job objects.
        Must be implemented by child classes.
        """
        pass

    def clean_text(self, text: str) -> str:
        """Helper to remove extra whitespace and html tags if needed."""
        if not text:
            return ""
        return " ".join(text.split())
