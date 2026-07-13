from abc import ABC, abstractmethod
from typing import List
from src.domain.entities import Browser, HistoryItem

class BrowserRepository(ABC):
    @abstractmethod
    def list_installed(self) -> List[Browser]:
        """Retrieve the list of installed web browsers on the system."""
        pass

    @abstractmethod
    def list_history(self, limit: int = 100) -> List[HistoryItem]:
        """Retrieve aggregated browsing history from installed web browsers."""
        pass

